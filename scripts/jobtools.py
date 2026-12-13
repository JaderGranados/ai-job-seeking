"""Shared helpers for the job-search scripts: config, HTTP, de-duplication, scoring."""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PERSONAL = ROOT / "personal"
UA = {"User-Agent": "Mozilla/5.0 (compatible; ai-job-seeking; personal job search)"}


def load_config():
    path = PERSONAL / "config.yml"
    if not path.exists():
        sys.exit("Missing personal/config.yml. Copy templates/config.example.yml to personal/config.yml and edit it.")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read()


def http_json(url, timeout=30):
    return json.loads(http_get(url, timeout))


def clean_html(text):
    text = re.sub(r"</(p|li|h\d|ul|div|br)>", "\n", str(text or ""))
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def flat(text):
    return re.sub(r"\s+", " ", clean_html(text))


def slug(url):
    return url.split("?")[0].rstrip("/").split("/")[-1]


def seen_keys():
    """Slugs/URLs already reviewed, applied to, or fetched before. Never loaded into the chat."""
    keys = set()
    for name in ("seen-jobs.md", "applications.md", ".seen-urls.txt"):
        path = PERSONAL / name
        if path.exists():
            for url in re.findall(r"https?://[^\s)|]+", path.read_text(encoding="utf-8")):
                keys.add(url.split("?")[0].rstrip("/"))
                keys.add(slug(url))
    return keys


def seen_titles():
    """(title prefix, company) pairs from seen-jobs.md, to catch reposts with new URLs."""
    pairs = set()
    path = PERSONAL / "seen-jobs.md"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            cols = [c.strip().lower() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 8 and re.match(r"\d{4}-", cols[0]):
                pairs.add((cols[4][:40], cols[5]))
    return pairs


def is_seen(url, keys):
    return url.split("?")[0].rstrip("/") in keys or slug(url) in keys


def has_kw(text, words):
    """Whole-word keyword match (so "node" does not match "nodes" or "anode")."""
    return any(re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text) for w in words)


def score(job, cfg):
    title = job["title"].lower()
    text = job["text"]
    s = 40
    head = title + " " + text[:600]
    if has_kw(head, cfg["stack_keywords"]):
        s += 15
    for word, pts in cfg.get("boost_keywords", {}).items():
        if word in text:
            s += pts
    if any(w in title or w in (job.get("level") or "").lower() for w in cfg.get("seniority_words", ["senior"])):
        s += 6
    if re.search(r"back-?end", title):
        s += 6
    if "full stack" in title or "full-stack" in title or "fullstack" in title:
        s -= 6
    if any(re.search(r"\b" + re.escape(w) + r"\b", title) for w in cfg.get("avoid_title", [])):
        s -= 15
    hits = sum(1 for w in cfg.get("avoid_text", []) if len(re.findall(r"\b" + re.escape(w) + r"\b", text)) >= 2)
    s -= min(20, 8 * hits)
    if re.search(r"junior|entry|mid-?level", (job.get("level") or "").lower()):
        s -= 6
    if re.search(r"\bmanager\b|director|staff|principal", title):
        s -= 8
    return max(0, min(95, s))
