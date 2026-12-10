#!/usr/bin/env python3
"""Convert a Markdown resume to an ATS-friendly PDF.

Usage: .venv/bin/python scripts/md_to_pdf.py INPUT.md [OUTPUT.pdf] [--a4]
Styling lives in templates/resume.css.
"""
import re
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    src = Path(args[0])
    out = Path(args[1]) if len(args) > 1 else src.with_suffix(".pdf")
    text = src.read_text(encoding="utf-8")
    html = markdown.markdown(text, extensions=["sane_lists", "nl2br"])
    # Make bare URLs clickable (ATS and humans both prefer full visible URLs).
    html = re.sub(r'(?<![">=])(https?://[^\s<)]+)', r'<a href="\1">\1</a>', html)
    title = re.search(r"<h1>(.*?)</h1>", html)
    name = re.sub(r"<[^>]+>", "", title.group(1)) if title else src.stem
    doc = f"<html><head><meta charset='utf-8'><title>{name} - Resume</title><meta name='author' content='{name}'></head><body>{html}</body></html>"
    css = (ROOT / "templates" / "resume.css").read_text(encoding="utf-8")
    if "--a4" in sys.argv:
        css = css.replace("size: Letter;", "size: A4;")
    HTML(string=doc).write_pdf(out, stylesheets=[CSS(string=css)])
    print(out)


if __name__ == "__main__":
    main()
