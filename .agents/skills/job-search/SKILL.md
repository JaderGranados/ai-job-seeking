---
name: job-search
description: Search the boards in data/boards.yml for jobs matching the user's profile, score each result, and write a shortlist. Use when the user wants to find jobs or run a new search.
---

# job-search

## Inputs
- `personal/profile.md` (target roles, location, remote preference, keywords, salary)
- `personal/seen-jobs.md` (registry of jobs already reviewed; create it from the format below if missing)
- `data/boards.yml` (boards with `status` of `confirmed` or `seed`; skip `disabled`)
- Optional from the user: specific query, location, boards, or pasted listings

## Steps
1. Read the profile and boards. If target roles or location are missing, ask first.
2. Build 2–4 queries from the profile's primary and secondary keywords (and the user's override, if any).
3. For each board:
   - `public-fetch`: fill `search_url_template` and use WebFetch; also use WebSearch with `site:<domain>` as a fallback.
   - `login-required` / `manual`: do not try to bypass. Ask the user to paste listings or links, then process them.
4. For each listing, capture title, company, location/remote, posted date, **number of applicants (only if the board shows it)**, URL, board, and key requirements. Open the posting if details are thin.
5. Score 0–100 against the profile: must-have skills (heaviest), seniority fit, location/remote and authorization fit, salary fit, industry preference, nice-to-haves. Subtract for red flags and excluded keywords. Give a clear bonus to listings open to candidates in the `primary_regions` from `data/boards.yml` (currently `latam` and `colombia`), and flag listings that restrict candidates to other regions as likely ineligible.
6. Remove duplicates across boards, listings already in `personal/applications.md`, and **listings already in `personal/seen-jobs.md`** (match by URL, or by company + title). Report how many were skipped as already seen. Re-show a seen job only if the user asks, or if its posting changed materially (e.g. reposted with a new date).
7. Write the top results (default 10) with `templates/job-shortlist.template.md` to `personal/shortlists/<YYYY-MM-DD>-<query-slug>.md`. Include two views of the same jobs: **by score** (highest first, ties broken by newest posting date) and **most recent first** (by posting date, newest first). Include a clickable `Link` column (`[Open](full-url)`) in **every** table that lists jobs (top matches by score, most recent first, below-cutoff, and `seen-jobs.md`), and make the `Link:` line in each Details entry a clickable link too. Show the posted date (`YYYY-MM-DD`) and the **Applicants** count on every entry; leave the Applicants cell **empty** when the board does not publish it (never write `n/a`, `0`, or an estimate); use `n/a` if the board does not publish it, and sort those last. Include boards skipped and why.
8. Append every job reviewed in this run (shortlisted and excluded alike) to `personal/seen-jobs.md`, with the outcome. Never delete or rewrite earlier rows.
9. Summarize the top results in chat as a table with a numbered first column **`#`** (1, 2, 3, ... in sort order) followed by **Score, Posted (YYYY-MM-DD), Applicants (empty if unknown), Title and company, Board, and a clickable Link** (`[Open](full-url)`), sorted by **score (highest first) and then by posted date (newest first)**, and add one line with the number of results found per board (so it is clear which boards actually produced matches). Then offer `analyze-job` for a deeper look at chosen jobs, then `tailor-resume`.

## Output
- `personal/shortlists/<date>-<query>.md`
- Updated `personal/seen-jobs.md`

## `personal/seen-jobs.md` format
```markdown
| First seen | Posted | Score | Outcome | Title | Company | Board | Link |
|------------|--------|-------|---------|-------|---------|-------|------|
```
Link is `[Open](full-url)`; duplicates are matched by the URL inside it. Outcome is `shortlisted`, `duplicate`, or `excluded: <reason>`.

## Sort order
Every results table (shortlist files and chat summaries) uses one rule: score descending, then posted date descending, with `n/a` dates last. When a score is revised (for example after `analyze-job`), re-sort the table instead of editing a row in place.

## Applicants column
The number of applicants is shown only when the board exposes it (for example Get on Board's `applications_count`, or the count a user pastes from LinkedIn). Himalayas, Hacker News, Jobicy, Working Nomads, RemoteOK, and We Work Remotely do not publish it, so the cell stays empty. The count is a snapshot from the day it was read; say so if it is old.

## Numbering
Every results table starts with a `#` column (1, 2, 3, ...) in the sort order, so the user can say "analyze number 1". Numbers refer to the **most recent results table shown in the chat**; when a new table is shown, it renumbers from 1 and replaces the previous one. If it is unclear which table the user means, show the current table again before acting.

## Rules
- Every entry needs a real URL and source board. Never invent listings; report an empty result honestly.
- Respect each board's terms: low request volume, no login bypass.
- Be explicit about gaps for each job; do not oversell fit.
