---
name: improve-resume
description: Create an improved version of an existing resume, based on a resume review and the user's profile. Use when the user wants a rewritten, better version of a CV, optionally as a stack-focused variant (e.g. Node/TypeScript, .NET, Rust).
---

# improve-resume

Produces a new resume file from an existing one. Unlike `tailor-resume` (one specific job posting), this creates a general-purpose improved version or a role/stack variant.

## Inputs
- Source resume: a file in `personal/resume/` or a previous version in `personal/improved/` (ask which if several exist)
- `personal/profile.md`
- Latest review in `personal/reviews/` (if none, run `resume-review` first or apply the review checklist inline)
- Optional: variant focus (e.g. a stack or role such as `backend`, `platform`, or `junior-<language>`) and language (`en` / `es`)

## Steps
1. Read the source resume, the profile, and the latest review. Confirm the variant, language, and target page length (default: 2 pages max).
2. Collect the answers to the review's "Questions for the user" that affect the rewrite (dates, metrics, project links). Ask for anything missing; leave a clearly marked `[TODO: ...]` placeholder instead of guessing.
3. Apply the review: restructure, split roles/promotions, reorder skills for the variant, rewrite bullets as action + result, vary verbs, condense old or low-value items, fix typos, add requested sections (e.g. Projects).
4. Check every line against the source and profile: no new skills, titles, dates, employers, or numbers unless the user confirmed them in this session.
5. Write the result to `personal/improved/<YYYY-MM-DD>-<variant>-<lang>.md` (ATS-friendly Markdown: single column, standard headings, plain text, full URLs).
6. Write a short `personal/improved/<YYYY-MM-DD>-<variant>-<lang>.changes.md` listing what changed, what was removed, and unresolved `[TODO]` items.
7. Offer export to PDF or DOCX (using the available pdf/docx skills) once no `[TODO]` remains.

## Output
- `personal/improved/<date>-<variant>-<lang>.md`
- `personal/improved/<date>-<variant>-<lang>.changes.md`

## Rules
- Honesty: only real, confirmed facts. Reword and reorder, never invent.
- Side projects: omit the Projects section unless the variant targets that technology (for example, include a Rust side project only in a Rust variant).
- Never overwrite the original resume or a previous improved version; always create a new dated file.
- Keep all output inside `personal/`.
- For a specific job posting, use `tailor-resume` instead.
