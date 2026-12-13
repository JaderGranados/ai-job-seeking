#!/usr/bin/env python3
"""OPTIONAL: search LinkedIn Jobs in a visible browser where YOU log in by hand.

Setup:  .venv/bin/pip install -r requirements-linkedin.txt && .venv/bin/playwright install chromium
Login:  .venv/bin/python scripts/linkedin_search.py --login      (log in yourself, Google works; it detects the login by itself)
Search: .venv/bin/python scripts/linkedin_search.py [--queries 3] [--record] [--top N]

Read before using: automating LinkedIn goes against its terms of use, even with your own account, and it can
get the account restricted. Use it at your own risk, ideally with low volume. The script never reads or stores
your password (the session lives in personal/.browser-profile/, gitignored), only reads search results, never
applies or messages, pauses between pages, and at a login wall, checkpoint, or captcha it keeps the window open so
you can finish it yourself (up to 3 minutes), never trying to get around it, and stops if it is not completed. Scores are quick scans of the title and company only: read the posting before deciding.
"""
import argparse
import random
import re
import sys
import time
import urllib.parse
from datetime import date, timedelta

from jobtools import PERSONAL, has_kw, is_seen, load_config, score, seen_keys, seen_titles

PROFILE = PERSONAL / ".browser-profile"
CHECK_WAIT = 180  # seconds to wait for the user to finish a login or security check by hand
MIN_SCORE_OFFSET = 10  # cards only show title and company, so the stack bonus is rarer than on other boards
BLOCKED = re.compile(r"checkpoint|authwall|captcha|/uas/|/login|challenge", re.I)
BLOCK_TEXT = re.compile(r"unusual activity|verify you.re a human|security verification|let.s do a quick security check", re.I)


def launch(p):
    PROFILE.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(str(PROFILE), headless=False, viewport={"width": 1280, "height": 900})


def parse_card(raw):
    """Pull title, company, and posted date out of a result card's visible text (lines of text)."""
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if lines and lines[0].lower().startswith("selected,"):
        lines[0] = lines[0][len("selected,"):].strip()
    clean = lambda t: re.sub(r"\s*\((verified job|promoted)\)\s*$", "", t, flags=re.I).strip()
    title = clean(lines[0]) if lines else ""
    company = ""
    for l in lines[1:]:
        if clean(l).lower() != title.lower() and not re.match(r"(posted|viewed|saved|easy apply|promoted)", l, re.I):
            company = l
            break
    posted = ""
    m = re.search(r"(\d+)\s*(minute|hour|day|week|month)s?\s+ago", raw, re.I)
    if m:
        days = {"minute": 0, "hour": 0, "day": 1, "week": 7, "month": 30}[m.group(2).lower()] * int(m.group(1))
        posted = (date.today() - timedelta(days=days)).isoformat()
    return title, company, posted, " ".join(lines)


def is_blocked(page):
    try:
        return bool(BLOCKED.search(page.url) or BLOCK_TEXT.search(page.inner_text("body")[:3000]))
    except Exception:
        return False


def pause(a=3.0, b=6.0):
    time.sleep(random.uniform(a, b))


def login(wait_seconds=300):
    """Open the login page and wait (no keyboard input needed) until the browser reaches a logged-in page."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.linkedin.com/login")
        print("Log in to LinkedIn in the browser window (email or Google). Waiting up to %d s..." % wait_seconds, flush=True)
        deadline = time.time() + wait_seconds
        ok = False
        while time.time() < deadline:
            try:
                url = ctx.pages[0].url if ctx.pages else ""
            except Exception:
                break
            if not ctx.pages:
                break
            if re.search(r"linkedin\.com/(feed|jobs|in/|mynetwork|messaging)", url) and not BLOCKED.search(url):
                ok = True
                pause(2, 3)  # let the session cookies settle
                break
            time.sleep(1)
        ctx.close()
        print("Session saved in personal/.browser-profile/." if ok else
              "Login not detected (window closed or timed out). Run --login again.")


def search(cfg, n_queries, debug=False):
    from playwright.sync_api import sync_playwright
    jobs, counts = [], {}
    print("Searching LinkedIn in a browser window. Do not touch it: it closes by itself when done. "
          "If a security check appears, I will tell you.", flush=True)
    with sync_playwright() as p:
        ctx = launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for q in cfg["queries"][:n_queries]:
            # f_WT=2: remote; f_TPR=r1209600: last 14 days; sortBy=DD: most recent first
            url = ("https://www.linkedin.com/jobs/search/?keywords=%s&location=%s&f_WT=2&f_TPR=r1209600&sortBy=DD"
                   % (urllib.parse.quote(q), urllib.parse.quote(cfg["country"])))
            page.goto(url, wait_until="domcontentloaded")
            pause()
            if is_blocked(page):
                print("LinkedIn is asking you to log in or complete a security check. Do it yourself in the open "
                      "window (this script never solves it); waiting up to %d s..." % CHECK_WAIT, flush=True)
                deadline = time.time() + CHECK_WAIT
                while is_blocked(page) and time.time() < deadline:
                    time.sleep(2)
                if is_blocked(page):
                    print("Stopped: the check was not completed. Run --login again or retry later.", file=sys.stderr)
                    break
                page.goto(url, wait_until="domcontentloaded")
                pause()
            # The results list loads lazily: scroll the last card into view a few times before reading.
            card_sel = "[componentkey^='job-card-component-ref-']"
            for _ in range(6):
                page.evaluate("(sel) => { const c = document.querySelectorAll(sel); if (c.length) c[c.length - 1].scrollIntoView(); }", card_sel)
                time.sleep(random.uniform(1.0, 2.0))
            cards = page.eval_on_selector_all(card_sel, "els => els.map(e => ({key: e.getAttribute('componentkey'), text: e.innerText || ''}))")
            if debug:
                with open(PERSONAL / ".linkedin-debug.html", "w", encoding="utf-8") as f:
                    f.write("%d card elements\n\n" % len(cards) + "\n\n---\n\n".join(c["text"] for c in cards[:4]))
            n, ids = 0, set()
            for c in cards:
                m = re.search(r"job-card-component-ref-(\d+)", c["key"] or "")
                if not m or m.group(1) in ids:
                    continue
                ids.add(m.group(1))
                title, company, posted, text = parse_card(c["text"])
                if not title:
                    continue
                n += 1
                jobs.append(dict(board="LinkedIn", title=title, company=company, posted=posted, applicants="", level="",
                                 url="https://www.linkedin.com/jobs/view/" + m.group(1),
                                 text=text.lower(), query=q))
            counts[q] = n
            pause(5, 9)
        ctx.close()
    return jobs, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--login", action="store_true", help="open LinkedIn so you can log in by hand")
    ap.add_argument("--queries", type=int, help="how many of the configured queries to run (default: linkedin.queries in the config, else 3)")
    ap.add_argument("--top", type=int)
    ap.add_argument("--debug", action="store_true", help="save the first result cards' HTML to personal/.linkedin-debug.html")
    ap.add_argument("--record", action="store_true", help="mark new jobs as seen and log the rows shown")
    args = ap.parse_args()
    try:
        import playwright  # noqa: F401
    except ImportError:
        sys.exit("Optional dependency missing. Run: .venv/bin/pip install -r requirements-linkedin.txt "
                 "&& .venv/bin/playwright install chromium")
    if args.login:
        return login()
    cfg = load_config()
    if not PROFILE.exists():
        sys.exit("No saved session. Run with --login first.")
    keys, titles = seen_keys(), seen_titles()
    n_queries = args.queries or (cfg.get("linkedin") or {}).get("queries", 3)
    jobs, counts = search(cfg, n_queries, args.debug)
    fresh = {j["url"]: j for j in jobs if not is_seen(j["url"], keys)}
    rows, seen_run = [], set()
    for j in sorted(fresh.values(), key=lambda j: j["posted"], reverse=True):
        k = (j["company"].lower(), j["title"].lower()[:40])
        if k in seen_run or (j["title"].lower()[:40], j["company"].lower()) in titles:
            continue
        seen_run.add(k)
        if any(w in (j["title"] + " " + j["company"]).lower() for w in cfg.get("exclude_text", [])):
            continue
        j["score"] = score(j, cfg)
        if j["score"] >= cfg.get("min_score", 55) - MIN_SCORE_OFFSET:
            rows.append(j)
    rows.sort(key=lambda j: (-j["score"], [-int(x) for x in j["posted"].split("-")] if j["posted"] else [0]))
    rows = rows[:args.top or cfg.get("top", 15)]
    print("LinkedIn results per query: " + "; ".join("%s %d" % (q, n) for q, n in counts.items()) +
          "; new %d" % len(fresh))
    print("Quick-scan scores from title and company only; read the posting before deciding.\n")
    print("| # | Score | Posted | Applicants | Title and company | Board | Link |")
    print("|---|-------|--------|------------|-------------------|-------|------|")
    for i, j in enumerate(rows, 1):
        label = (j["title"][:60] + (" - " + j["company"] if j["company"] else "")).replace("|", "/")
        print("| %d | %d | %s | %s | %s | %s | [Open](%s) |" % (i, j["score"], j["posted"] or "n/a", "", label, j["board"], j["url"]))
    if not rows:
        print("(no new relevant jobs)")
    if args.record:
        with open(PERSONAL / ".seen-urls.txt", "a", encoding="utf-8") as f:
            f.writelines(u + "\n" for u in fresh)
        with open(PERSONAL / "seen-jobs.md", "a", encoding="utf-8") as f:
            for j in rows:
                f.write("| %s | %s | %d | shortlisted (quick scan) | %s | %s | %s | [Open](%s) |\n" % (
                    date.today().isoformat(), j["posted"] or "n/a", j["score"], j["title"].replace("|", "/")[:80],
                    j["company"].replace("|", "/"), j["board"], j["url"]))
        print("\nRecorded %d fetched URLs as seen and %d rows in seen-jobs.md." % (len(fresh), len(rows)))


if __name__ == "__main__":
    main()
