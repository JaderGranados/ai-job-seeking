# Job search and analysis

- Every results table (files and chat) has: `#` (1, 2, 3, ...), Score, Posted (`YYYY-MM-DD`), Applicants (empty when the board does not show it), Title and company, Board, and a clickable Link (`[Open](url)`). Sort by score descending, then posted date descending; `n/a` dates last. Re-sort after any score change.
- Numbers refer to the most recent table shown in the chat. A new table renumbers from 1. If unsure which table is meant, show it again before acting.
- Search with `scripts/search_boards.py` and read postings with `scripts/posting.py`; do not write ad-hoc code that prints raw API results into the chat. Do not load `personal/seen-jobs.md` in full: the scripts de-duplicate against it. Append reviewed jobs to it; never rewrite earlier rows.
- **Scores from keyword scans are preliminary.** They have overrated postings that turned out to require Python, React, or specialized experience. Read the full posting (`analyze-job`) before recommending an application, and say when a score is a quick scan.
- Check for hidden requirements: React or front-end, a different primary language, C1-level English, on-call duty, US-only hiring, time-zone windows, and contractor versus employee.
- Report how many results each board produced, and be honest when a search finds little.
- Salary comparisons use the target range in `personal/config.yml` (`salary`); say when a posting does not publish pay.
