#!/usr/bin/env python3
"""Search the public job boards, filter by region, drop jobs already seen, and print a compact table.

Usage: .venv/bin/python scripts/search_boards.py [--boards himalayas,getonboard] [--record] [--top N]

Reads personal/config.yml. Prints only a compact summary, so the agent does not need to load raw API
results. Scores are quick keyword scans: read the full posting (scripts/posting.py) before deciding.
--record marks every new job as seen (personal/.seen-urls.txt) and logs the rows shown in seen-jobs.md.
Boards that need a login or block automation (LinkedIn, Indeed, Workana, HireLATAM) are never searched.
"""
import argparse
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone

from jobtools import PERSONAL, flat, has_kw, http_get, http_json, is_seen, load_config, score, seen_keys, seen_titles

today = lambda: date.today().isoformat()
iso = lambda ts: datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def region_ok(text, cfg):
    t = (text or "").lower()
    return not t or any(m in t for m in cfg["region_markers"]) or cfg["country"].lower() in t


def himalayas(cfg):
    out = []
    for q in cfg["queries"]:
        for page in (1, 2):
            try:
                data = http_json("https://himalayas.app/jobs/api/search?q=%s&page=%d" % (urllib.parse.quote(q), page))
            except Exception:
                break
            for j in data["jobs"]:
                places = j.get("locationRestrictions") or []
                if places and cfg["country"] not in places:
                    continue
                url = (j.get("applicationLink") or j["guid"]).split("?")[0]
                out.append(dict(board="Himalayas", title=j["title"], company=j["companyName"], posted=iso(j["pubDate"]),
                                applicants="", level=(j.get("seniority") or [""])[0], url=url,
                                text=(j["title"] + " " + flat(j["description"])).lower()))
            time.sleep(0.3)
    return out


def getonboard(cfg):
    out = []
    for q in cfg["queries"]:
        for page in (1, 2, 3):
            try:
                data = http_json("https://www.getonbrd.com/api/v0/search/jobs?query=%s&per_page=20&page=%d" % (urllib.parse.quote(q), page))
            except Exception:
                break
            for x in data["data"]:
                a = x["attributes"]
                places = a.get("countries") or []
                remote = a.get("remote_modality")
                ok = (remote == "fully_remote" and (not places or "Remote" in places or cfg["country"] in places)) or (
                    remote == "remote_local" and cfg["country"] in places)
                if not ok:
                    continue
                text = " ".join(flat(a.get(k)) for k in ("title", "description", "functions", "desirable", "projects")).lower()
                out.append(dict(board="Get on Board", title=a["title"], company="",
                                posted=iso(a["published_at"]), applicants=a.get("applications_count") or "", level="",
                                url="https://www.getonbrd.com/jobs/" + x["id"], text=text))
            if page >= data.get("meta", {}).get("total_pages", 1):
                break
            time.sleep(0.3)
    return out


def jobicy(cfg):
    out = []
    geo = "&geo=latam" if "latam" in cfg.get("primary_regions", []) else ""
    for q in cfg["queries"][:6]:
        try:
            data = http_json("https://jobicy.com/api/v2/remote-jobs?count=50%s&tag=%s" % (geo, urllib.parse.quote(q)))
        except Exception:
            continue
        for j in data.get("jobs", []):
            if not region_ok(j.get("jobGeo"), cfg) or not j.get("jobGeo"):
                continue
            if not any(m in j["jobGeo"].lower() for m in cfg["region_markers"]) and cfg["country"].lower() not in j["jobGeo"].lower():
                continue
            out.append(dict(board="Jobicy", title=j["jobTitle"], company=j["companyName"], posted=j["pubDate"][:10], applicants="",
                            level=str(j.get("jobLevel") or ""), url=j["url"].split("?")[0],
                            text=(j["jobTitle"] + " " + flat(j["jobDescription"])).lower()))
    return out


def workingnomads(cfg):
    out = []
    try:
        data = http_json("https://www.workingnomads.com/api/exposed_jobs/")
    except Exception:
        return out
    for j in data:
        if not region_ok(j.get("location"), cfg) or not j.get("location"):
            continue
        out.append(dict(board="Working Nomads", title=j["title"], company=j["company_name"], posted=j["pub_date"][:10], applicants="",
                        level="", url=j["url"], text=(j["title"] + " " + flat(j["description"])).lower()))
    return out


def remoteok(cfg):
    out = []
    try:
        data = http_json("https://remoteok.com/api")[1:]
    except Exception:
        return out
    for j in data:
        loc = (j.get("location") or "").lower()
        if re.search(r"(us|usa|u\.s\.|canada|uk|europe|eu)\b.*only|only.*(us|usa|canada)", loc):
            continue
        out.append(dict(board="RemoteOK", title=j.get("position", ""), company=j.get("company", ""), posted=(j.get("date") or "")[:10],
                        applicants="", level="", url=j.get("url", ""),
                        text=(j.get("position", "") + " " + " ".join(j.get("tags", [])) + " " + flat(j.get("description"))).lower()))
    return out


def weworkremotely(cfg):
    out = []
    for cat in ("remote-back-end-programming-jobs", "remote-full-stack-programming-jobs"):
        try:
            root = ET.fromstring(http_get("https://weworkremotely.com/categories/%s.rss" % cat))
        except Exception:
            continue
        for it in root.iter("item"):
            title = it.findtext("title") or ""
            region = (it.findtext("{*}region") or "").lower()
            if re.search(r"(usa|canada|us)\b.*only|only", region) and not any(m in region for m in cfg["region_markers"]):
                continue
            out.append(dict(board="We Work Remotely", title=title, company="", posted=datetime.strptime(it.findtext("pubDate")[5:16], "%d %b %Y").strftime("%Y-%m-%d") if it.findtext("pubDate") else "",
                            applicants="", level="", url=(it.findtext("link") or "").split("?")[0],
                            text=(title + " " + flat(it.findtext("description"))).lower()))
    return out


def hackernews(cfg):
    out = []
    try:
        threads = http_json("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&hitsPerPage=5")["hits"]
        tid = [h["objectID"] for h in threads if "Who is hiring" in h["title"]][0]
    except Exception:
        return out
    for q in cfg["queries"][:4]:
        try:
            hits = http_json("https://hn.algolia.com/api/v1/search_by_date?tags=comment,story_%s&query=%s&hitsPerPage=40" % (tid, urllib.parse.quote(q)))["hits"]
        except Exception:
            continue
        for h in hits:
            text = flat(h.get("comment_text")).lower()
            if "remote" in text and any(m in text for m in cfg["region_markers"]):
                out.append(dict(board="Hacker News", title=flat(h.get("comment_text"))[:70], company="", posted=h["created_at"][:10], applicants="",
                                level="", url="https://news.ycombinator.com/item?id=" + h["objectID"], text=text))
    return out


BOARDS = {"himalayas": himalayas, "getonboard": getonboard, "jobicy": jobicy, "workingnomads": workingnomads,
          "remoteok": remoteok, "weworkremotely": weworkremotely, "hackernews": hackernews}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--boards", default=",".join(BOARDS), help="comma-separated: " + ", ".join(BOARDS))
    ap.add_argument("--top", type=int)
    ap.add_argument("--record", action="store_true", help="mark new jobs as seen and log the rows shown")
    args = ap.parse_args()
    cfg = load_config()
    top = args.top or cfg.get("top", 15)
    keys = seen_keys()
    titles = seen_titles()
    counts, rows, fresh = {}, [], {}
    for name in args.boards.split(","):
        jobs = BOARDS[name.strip()](cfg)
        new = [j for j in jobs if j["url"] and not is_seen(j["url"], keys)]
        counts[name] = (len(jobs), len({j["url"] for j in new}))
        for j in new:
            fresh[j["url"]] = j
    seen_titles_run = set()
    for j in sorted(fresh.values(), key=lambda j: j["posted"], reverse=True):
        key = (j["company"].lower(), j["title"].lower()[:40])
        if key in seen_titles_run or (j["title"].lower()[:40], j["company"].lower()) in titles:
            continue
        seen_titles_run.add(key)
        head = j["title"].lower() + " " + j["text"][:900]
        if not has_kw(head, cfg["stack_keywords"]) or any(p in (j["title"].lower() + " " + j["text"][:300]) for p in cfg.get("exclude_text", [])):
            continue
        j["score"] = score(j, cfg)
        if j["score"] >= cfg.get("min_score", 55):
            rows.append(j)
    rows.sort(key=lambda j: (-j["score"], [-int(x) for x in j["posted"].split("-")] if j["posted"] else [0]))
    rows = rows[:top]
    print("Boards (eligible fetched / new): " + "; ".join("%s %d/%d" % (k, a, b) for k, (a, b) in counts.items()))
    print("Quick-scan scores only; read the posting (scripts/posting.py) before deciding.\n")
    print("| # | Score | Posted | Applicants | Title and company | Board | Link |")
    print("|---|-------|--------|------------|-------------------|-------|------|")
    for i, j in enumerate(rows, 1):
        label = j["title"][:60] + (" - " + j["company"] if j["company"] else "")
        print("| %d | %d | %s | %s | %s | %s | [Open](%s) |" % (i, j["score"], j["posted"], j["applicants"], label, j["board"], j["url"]))
    if not rows:
        print("(no new relevant jobs)")
    if args.record:
        with open(PERSONAL / ".seen-urls.txt", "a", encoding="utf-8") as f:
            f.writelines(u + "\n" for u in fresh)
        with open(PERSONAL / "seen-jobs.md", "a", encoding="utf-8") as f:
            for j in rows:
                f.write("| %s | %s | %d | shortlisted (quick scan) | %s | %s | %s | [Open](%s) |\n" % (
                    today(), j["posted"], j["score"], j["title"].replace("|", "/")[:80], j["company"], j["board"], j["url"]))
        print("\nRecorded %d fetched URLs as seen and %d rows in seen-jobs.md." % (len(fresh), len(rows)))


if __name__ == "__main__":
    main()
