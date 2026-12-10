---
name: job-search
description: Search the boards in data/boards.yml for jobs matching the user's profile, score each result, and write a shortlist. Use when the user wants to find jobs or run a new search.
---

# job-search

## Inputs
- `personal/profile.md` (target roles, location, remote preference, keywords, salary)
- `data/boards.yml` (boards with `status` of `confirmed` or `seed`; skip `disabled`)
- Optional from the user: specific query, location, boards, or pasted listings

## Steps
1. Read the profile and boards. If target roles or location are missing, ask first.
2. Build 2–4 queries from the profile's primary and secondary keywords (and the user's override, if any).
3. For each board:
   - `public-fetch`: fill `search_url_template` and use WebFetch; also use WebSearch with `site:<domain>` as a fallback.
   - `login-required` / `manual`: do not try to bypass. Ask the user to paste listings or links, then process them.
4. For each listing, capture title, company, location/remote, posted date, URL, board, and key requirements. Open the posting if details are thin.
5. Score 0–100 against the profile: must-have skills (heaviest), seniority fit, location/remote and authorization fit, salary fit, industry preference, nice-to-haves. Subtract for red flags and excluded keywords. Give a clear bonus to listings open to candidates in the `primary_regions` from `data/boards.yml` (currently `latam` and `colombia`), and flag listings that restrict candidates to other regions as likely ineligible.
6. Remove duplicates across boards and listings already in `personal/applications.md`.
7. Write the top results (default 10) with `templates/job-shortlist.template.md` to `personal/shortlists/<YYYY-MM-DD>-<query-slug>.md`. Include boards skipped and why.
8. Summarize the top 3–5 in chat and offer `tailor-resume` for chosen jobs.

## Output
- `personal/shortlists/<date>-<query>.md`

## Rules
- Every entry needs a real URL and source board. Never invent listings; report an empty result honestly.
- Respect each board's terms: low request volume, no login bypass.
- Be explicit about gaps for each job; do not oversell fit.
