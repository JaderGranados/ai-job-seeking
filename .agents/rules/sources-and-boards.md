# Sources and boards

- Respect each board's `access` field in `data/boards.yml`. `public-fetch`: the agent may search it at low volume. `login-required` and `manual`: never automate or bypass logins or captchas; ask the user to paste listings or the posting text.
- Do not probe login-required sites with automated requests (the harness may block it, rightly).
- **Only exception: LinkedIn through `scripts/linkedin_search.py`.** It is optional, off by default (the board stays `disabled`, and `linkedin.enabled` in `personal/config.yml` is `false`), and runs only when the user asks for it or has set `linkedin.enabled: true` themselves (never turn it on for them). The user logs in by hand in a visible browser; the agent never asks for, reads, or stores credentials or cookies, and never tries to get around a login wall, checkpoint, or captcha (the script leaves the window open so the user can finish it by hand; if it is not completed, stop and tell the user). Keep volume low, read-only, no applying or messaging. Remind the user once that this goes against LinkedIn's terms and can restrict their account. Do not extend this exception to other sites.
- Prefer public APIs and feeds over scraping HTML. Keep request volume low.
- `primary_regions` and `country` in `personal/config.yml` are prioritized. Flag listings restricted to other regions as likely ineligible, and check country lists, time-zone windows, and residency rules in the posting itself.
- Do not mark a board `public-fetch` without verifying it. Record what was verified and the date in the board's notes.
- Board statuses: `seed` (unvalidated suggestion), `confirmed` (validated or requested by the user), `disabled` (kept as history, not searched).
- Job boards run by an applicant tracking system (Greenhouse, Lever, Ashby, Gem) have per-company public APIs; they are only useful for companies the user wants to track.
