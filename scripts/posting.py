#!/usr/bin/env python3
"""Print a compact, clean version of one job posting, so the agent does not read raw pages or API dumps.

Usage: .venv/bin/python scripts/posting.py URL [--full]

Supported: Himalayas, Get on Board, Gem, Recruitee, Hacker News comments, and other public pages
(JSON-LD JobPosting or plain text). Login-required sites (LinkedIn, Indeed, ...) are refused: paste the
posting text instead. Output is trimmed to about 6,000 characters unless --full is given.
"""
import json
import re
import sys
import urllib.parse
from datetime import datetime, timezone

from jobtools import clean_html, flat, http_get, http_json, slug

REFUSE = ("linkedin.com", "indeed.com", "workana.com", "hirelatam.com", "glassdoor.com")
LIMIT = 6000
iso = lambda ts: datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def himalayas(url):
    s = slug(url)
    q = urllib.parse.quote(" ".join(re.split(r"[-_]", s)[:7]))
    for page in (1, 2):
        for j in http_json("https://himalayas.app/jobs/api/search?q=%s&page=%d" % (q, page))["jobs"]:
            if s in (j.get("applicationLink") or ""):
                sal = "%s-%s %s %s" % (j.get("minSalary"), j.get("maxSalary"), j.get("currency"), j.get("salaryPeriod")) if j.get("minSalary") else "not stated"
                return dict(Title=j["title"], Company=j["companyName"], Type=j.get("employmentType"), Level=", ".join(j.get("seniority") or []),
                            Salary=sal, Posted=iso(j["pubDate"]), Expires=iso(j["expiryDate"]),
                            Countries=", ".join(j.get("locationRestrictions") or []) or "no restriction listed",
                            Timezones=str(j.get("timezoneRestrictions")), text=clean_html(j["description"]))
    return None


def getonboard(url):
    s = slug(url)
    q = urllib.parse.quote(" ".join(s.split("-")[:6]))
    for page in (1, 2, 3):
        for x in http_json("https://www.getonbrd.com/api/v0/search/jobs?query=%s&per_page=20&page=%d" % (q, page))["data"]:
            if x["id"] == s:
                a = x["attributes"]
                parts = ["## " + k + "\n" + clean_html(a.get(k)) for k in ("description", "functions", "desirable", "benefits", "projects") if clean_html(a.get(k))]
                return dict(Title=a["title"], Modality=a.get("remote_modality"), Countries=", ".join(a.get("countries") or []),
                            Salary="%s-%s USD/month" % (a.get("min_salary"), a.get("max_salary")) if a.get("min_salary") else "not stated",
                            Posted=iso(a["published_at"]), Applicants=a.get("applications_count"), Language=a.get("lang"), text="\n".join(parts))
    return None


def gem(url):
    parts = urllib.parse.urlparse(url).path.strip("/").split("/")
    company, job_id = parts[0], parts[1]
    for j in http_json("https://api.gem.com/job_board/v0/%s/job_posts/" % company):
        if job_id in j.get("absolute_url", ""):
            return dict(Title=j["title"], Company=company, Type=j.get("employment_type"), Location=(j.get("location") or {}).get("name"),
                        Posted=(j.get("first_published_at") or "")[:10], text=j.get("content_plain") or clean_html(j.get("content")))
    return None


def recruitee(url):
    host = urllib.parse.urlparse(url).netloc
    s = slug(url)
    for o in http_json("https://%s/api/offers/" % host)["offers"]:
        if o["slug"] == s:
            return dict(Title=o["title"], Company=host.split(".")[0], Type=o.get("employment_type_code"), Remote=o.get("remote"),
                        Posted=(o.get("published_at") or "")[:10], Salary=str(o.get("salary")) if (o.get("salary") or {}).get("min") else "not stated",
                        text=clean_html(o.get("description")) + "\n## Requirements\n" + clean_html(o.get("requirements")))
    return None


def hackernews(url):
    item = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["id"][0]
    d = http_json("https://hn.algolia.com/api/v1/items/" + item)
    return dict(Title="Hacker News comment", Posted=(d.get("created_at") or "")[:10], text=clean_html(d.get("text")))


def generic(url):
    page = http_get(url).decode("utf-8", "ignore")
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return dict(Title=d.get("title"), Posted=d.get("datePosted"), Expires=d.get("validThrough"), Type=d.get("employmentType"),
                        Salary=json.dumps(d.get("baseSalary")) if d.get("baseSalary") else "not stated", text=clean_html(d.get("description")))
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    return dict(Title=(re.findall(r"<title>(.*?)</title>", page, re.S) or [""])[0].strip(), text=clean_html(body))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    url = args[0]
    host = urllib.parse.urlparse(url).netloc.lower()
    if any(h in host for h in REFUSE):
        sys.exit("This site requires a login or blocks automation. Paste the posting text instead (title, company, location, description, salary, date).")
    handler = generic
    for key, fn in (("himalayas.app", himalayas), ("getonbrd.com", getonboard), ("jobs.gem.com", gem), ("recruitee.com", recruitee), ("news.ycombinator.com", hackernews)):
        if key in host:
            handler = fn
    data = handler(url)
    if not data:
        sys.exit("Posting not found (it may be closed or the link changed). Paste the text if you have it.")
    text = data.pop("text", "")
    for k, v in data.items():
        if v not in (None, "", "None"):
            print("%s: %s" % (k, v))
    print("Link: " + url + "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    if "--full" not in sys.argv and len(text) > LIMIT:
        text = text[:LIMIT] + "\n[...trimmed; use --full for the rest]"
    print(text)


if __name__ == "__main__":
    main()
