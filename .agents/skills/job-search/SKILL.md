---
name: job-search
description: Search the job boards in data/boards.yml for jobs matching the user's profile, score each result, and write a shortlist. Use when the user wants to find jobs or run a new search.
---

# job-search

## Inputs
- `personal/profile.md` (target roles, location, remote preference, salary)
- `personal/config.yml` (queries, country and regions, keywords, salary; copy it from `templates/config.example.yml`)
- `data/boards.yml` (boards with `status` `confirmed` or `seed`; skip `disabled`)
- Optional from the user: a specific query, board list, or pasted listings

## Steps
1. Read only the Target part of the profile and the config. If target roles, location, or `personal/config.yml` are missing, ask first.
2. Run `.venv/bin/python scripts/search_boards.py` (use `--boards himalayas,getonboard` to limit; `--record` to log results). It searches the `public-fetch` boards, filters by region, drops jobs already seen or applied to (including reposts), and prints a compact numbered table with one line of results per board. Do not write ad-hoc code that prints raw API results into the chat.
3. For `login-required` and `manual` boards (for example LinkedIn, Indeed, Workana), do not search them. Ask the user to paste listings or links, and score the pasted rows with the same table format. Exception for LinkedIn: run `.venv/bin/python scripts/linkedin_search.py` (after `search_boards.py`, merging both tables into one sorted table) when `linkedin.enabled: true` in `personal/config.yml` (the user's standing consent; the default is `false`) or when the user explicitly asks for it. It requires the user's own setup (`requirements-linkedin.txt` and `--login`). Mention the terms-of-use risk once per session. Tell the user to wait and not touch the window (it closes by itself); if a login wall or security check appears, the user finishes it by hand in the open window. If it is not completed, or the browser is not set up, report it, do not retry, and fall back to pasted listings. Never run it when the flag is off and the user did not ask.
4. Scores are quick keyword scans. For the jobs worth keeping, read the posting with `.venv/bin/python scripts/posting.py <url>` and check for hidden requirements (see `.agents/rules/job-search-and-analysis.md`). Correct the scores and re-sort.
5. Write the shortlist to `personal/shortlists/<YYYY-MM-DD>-<query-slug>.md` using `templates/job-shortlist.template.md`: the table by score and the table most recent first, a Details entry per job, jobs excluded with reasons, and the number of results per board.
6. Log the outcome of each job reviewed by appending rows to `personal/seen-jobs.md` (never rewrite earlier rows). The script already logs the rows it shows when run with `--record`.
7. Summarize in chat with the numbered table, then offer `analyze-job` for a deeper look at chosen jobs, then `tailor-resume`.

## Table columns
`#`, Score, Posted (`YYYY-MM-DD`), Applicants (empty when the board does not publish it; never `n/a` or an estimate), Title and company, Board, and a clickable Link (`[Open](full-url)`). Sort by score descending, then posted date descending (`n/a` dates last). Re-sort after any score change. The `#` numbers refer to the most recent table shown in the chat; a new table renumbers from 1.

## `personal/seen-jobs.md` format
```markdown
| First seen | Posted | Score | Outcome | Title | Company | Board | Link |
|------------|--------|-------|---------|-------|---------|-------|------|
```
Outcome is `shortlisted`, `duplicate`, or `excluded: <reason>`. Do not load this file in full; the scripts de-duplicate against it.

## Rules
- Every entry needs a real URL and source board. Never invent listings; report an empty result honestly.
- Respect each board's terms: low request volume, no login bypass.
- Be explicit about gaps for each job; do not oversell fit.
