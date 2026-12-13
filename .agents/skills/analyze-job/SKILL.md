---
name: analyze-job
description: Analyze a single job posting against the user's profile and give an apply/skip verdict with a requirements map, eligibility check, red flags, and application angle. Use when the user shares a job link or picks a job from a shortlist and asks if it is worth applying.
---

# analyze-job

## Inputs
- A job URL, a pasted description, a row number ("#3") from the most recent results table in the chat, or an entry from `personal/shortlists/` or `personal/seen-jobs.md`
- `personal/profile.md` (target roles, location, salary, work authorization, skills)
- Optional: `personal/improved/` resume, to cite evidence

## Steps
1. Get the full posting with `.venv/bin/python scripts/posting.py <url>` (Himalayas, Get on Board, Gem, Recruitee, Hacker News, and other public pages; trimmed output). For login-required boards (LinkedIn, Indeed) ask the user to paste the text. If the posting cannot be read in full, say so and analyze only what is available.
2. Extract: title, company, employment type, seniority, stack, responsibilities, requirements (must vs. nice), compensation, location and time-zone rules, language, posted and expiry dates, and anything about the team or process.
3. Run the eligibility check against the profile: the work arrangement, country and region rules, relocation limits, and time-zone overlap from the profile and `personal/config.yml`, employee vs. contractor preference, degree/certification demands.
4. Map each requirement to evidence in the profile/resume as **Met**, **Partial**, or **Gap**. Cite the specific role or project. Never claim a skill the profile does not support.
5. List green flags and red flags/unknowns (vague scope, unpaid trial or test, no salary, unrealistic stack list, "US only", constant on-call, very junior pay for senior ask, scam signs such as asking for payment or personal documents upfront).
6. Compare compensation with the target in `personal/config.yml` (`salary`) and the employment preference in the profile. If none is published, mark it unknown and add it to the recruiter questions.
7. Give a verdict: **Apply**, **Apply with tailoring**, **Stretch**, or **Skip**, with a fit score 0–100 and the biggest risk in one sentence.
8. Recommend the resume variant and the honest angle, plus questions to ask the recruiter.
9. Write `personal/analyses/<company>-<role-slug>.md` using `templates/job-analysis.template.md` (include a clickable link to the posting). Summarize the verdict in chat.
10. If the job is not yet in `personal/seen-jobs.md`, append it. Offer `tailor-resume` for Apply/Stretch verdicts and `application-tracker` once the user applies.

## Output
- `personal/analyses/<company>-<role>.md`

## Rules
- Honesty: separate what the posting says from what is inferred, and label inferences.
- Every claim about the job must come from the posting or a cited source; say "not stated" instead of guessing.
- Keep personal data inside `personal/`.
