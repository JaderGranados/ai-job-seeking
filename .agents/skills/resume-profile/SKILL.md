---
name: resume-profile
description: Read the user's resume from personal/resume/ and build a structured candidate profile at personal/profile.md. Use when the user adds or updates a resume, or asks for a profile.
---

# resume-profile

## Inputs
- A resume in `personal/resume/` (PDF preferred; DOCX or Markdown also fine).

## Steps
1. List `personal/resume/`. If empty, ask the user to add their resume and stop. If several files exist, ask which one is current.
2. Read the resume (for PDFs, use the PDF reading tool; read all pages).
3. Fill `templates/profile.template.md` using only facts present in the resume. Do not infer or invent.
4. For `Target`, `Contact & Logistics`, and any other missing fields, ask the user concise questions (target roles, location, remote preference, work authorization, salary, languages, industries to avoid). Record answers.
5. Derive `Search Keywords` (primary, secondary, exclude) from skills and target roles.
6. List `Strengths`, `Gaps / Risks` (honest, relative to target roles), and `Open Questions`.
7. Write the result to `personal/profile.md`. If it already exists, show a short summary of what changed and overwrite only after the user agrees.

## Output
- `personal/profile.md`

## Rules
- Keep personal data inside `personal/`.
- Preserve the resume's language for quoted achievements; write analysis in English.
