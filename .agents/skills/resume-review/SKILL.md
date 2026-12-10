---
name: resume-review
description: Review the user's resume against their profile and target roles, and report what to keep, change, remove, and add. Use when the user asks what to improve in their resume.
---

# resume-review

## Inputs
- `personal/profile.md` (run `resume-profile` first if missing)
- The resume in `personal/resume/`

## Steps
1. Read the profile and the resume. Confirm target roles and language of the resume; ask if missing.
2. Evaluate against `templates/review.template.md`: structure, summary, achievements (quantified?), keywords for target roles, ATS friendliness, length, consistency, timeline gaps, links, spelling and grammar in the resume's language.
3. Classify findings into **Keep**, **Change**, **Remove**, and **Add**. For each Change, give the current text, a concrete rewrite, and the reason.
4. Rewrites may only use facts from the resume. If a stronger rewrite needs a number or detail, put it under "Questions for the user" instead of guessing.
5. Rank the top 3 highest-impact changes in the Verdict.
6. Write to `personal/reviews/<YYYY-MM-DD>-review.md` and summarize the verdict in chat.

## Output
- `personal/reviews/<date>-review.md`

## Rules
- Be specific and actionable; avoid generic advice.
- Never fabricate experience, metrics, or skills.
