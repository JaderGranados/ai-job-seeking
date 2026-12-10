---
name: export-resume
description: Convert a Markdown resume (from personal/improved/ or personal/tailored/) into an ATS-friendly PDF using the repo's template. Use when the user wants a PDF to send or upload with an application.
---

# export-resume

Converts a `.md` resume to PDF with `scripts/md_to_pdf.py` and the stylesheet `templates/resume.css`.

## Inputs
- A resume file: `personal/improved/<...>.md` or `personal/tailored/<company>-<role>/resume.md`
- Optional: `--a4` for A4 paper (default is US Letter)

## Steps
1. Check the source has no `[TODO` placeholders (`grep -n "TODO" <file>`). If any remain, stop and resolve them with the user first.
2. Set up the tooling once if `.venv/` is missing: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
3. Convert: `.venv/bin/python scripts/md_to_pdf.py <input.md> [<output.pdf>]`. The default output sits next to the source with a `.pdf` extension.
4. Verify:
   - `pdfinfo <file>.pdf` shows at most 2 pages.
   - `pdftotext -layout <file>.pdf -` returns clean, correctly ordered text (proves ATS can read it).
   - Look at the pages (read the PDF) for bad page breaks, cut lines, or overflow.
5. Report the output path, page count, and any layout issue. If the layout is off, adjust `templates/resume.css` (never edit the Markdown content to fix layout).

## Output
- `<resume>.pdf` next to the Markdown source, inside `personal/`

## Best practices built into the template
- Single column, no tables, images, icons, text boxes, or graphics, so parsers read it in order.
- Real selectable text with embedded standard fonts (Liberation Sans, Arial/Helvetica fallback), 10 pt body.
- Standard section headings (Professional Summary, Professional Experience, Technical Skills, Education, Certifications, Languages).
- Reverse-chronological experience, 2 pages maximum, full visible URLs for LinkedIn/GitHub.
- PDF title and author metadata set from the resume name.

## Rules
- Keep outputs inside `personal/`; never commit PDFs (they contain personal data).
- Do not change resume content during export. Content edits belong in `improve-resume` or `tailor-resume`.
- If a posting asks for DOCX instead of PDF, use the docx skill on the Markdown.
