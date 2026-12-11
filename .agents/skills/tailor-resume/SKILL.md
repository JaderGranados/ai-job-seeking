---
name: tailor-resume
description: Tailor the user's resume and draft a cover letter for a specific job posting, in English or Spanish. Use when the user picks a job to apply to.
---

# tailor-resume

## Inputs
- A job URL or pasted description, a row number ("#3") from the most recent results table in the chat, or an entry from a shortlist
- `personal/profile.md` and the resume in `personal/resume/`

## Steps
1. Read the job posting fully. Extract required and preferred skills, responsibilities, keywords, seniority, and the posting's language.
2. Choose the output language (the posting's language unless the user says otherwise). Confirm if ambiguous.
3. Map posting requirements to profile evidence. List matches, partial matches, and gaps.
4. Produce, in `personal/tailored/<company>-<role>/`:
   - `resume.md`: reordered and reworded version emphasizing relevant facts and posting keywords.
   - `cover-letter.md`: concise (under 250 words), specific to the company and role.
   - `notes.md`: requirement-to-evidence map, gaps, and interview talking points.
5. Tell the user what changed relative to the base resume and any gaps to be ready for.

## Output
- `personal/tailored/<company>-<role>/{resume,cover-letter,notes}.md`

## Rules
- Honesty first: reorder, emphasize, and reword real experience only. Never add skills, tools, titles, dates, or metrics that are not in the profile or confirmed by the user.
- Mirror posting keywords only where they truthfully apply.
- Ask before including anything new.
- Side projects: omit the Projects section by default. Include a personal project only when the posting targets that technology (for example, the user's Rust project only for Rust roles). In other resumes, a short mention in the skills line (e.g. "Rust (personal projects)") is enough.
