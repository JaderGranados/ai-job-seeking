# Sources and boards

- Respect each board's `access` field in `data/boards.yml`. `public-fetch`: the agent may search it at low volume. `login-required` and `manual`: never automate or bypass logins or captchas; ask the user to paste listings or the posting text.
- Do not probe login-required sites with automated requests (the harness may block it, rightly).
- Prefer public APIs and feeds over scraping HTML. Keep request volume low.
- `primary_regions` in `data/boards.yml` (currently `latam`, `colombia`) are prioritized. Flag listings restricted to other regions as likely ineligible, and check country lists, time-zone windows, and residency rules in the posting itself.
- Do not mark a board `public-fetch` without verifying it. Record what was verified and the date in the board's notes.
- Board statuses: `seed` (unvalidated suggestion), `confirmed` (validated or requested by the user), `disabled` (kept as history, not searched).
- Job boards run by an applicant tracking system (Greenhouse, Lever, Ashby, Gem) have per-company public APIs; they are only useful for companies the user wants to track.
