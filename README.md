# ai-job-seeking

An AI-agent-driven toolkit for job hunting. Drop in your resume and the agent will build your profile, review and improve your resume, search a curated list of job boards, analyze and tailor applications per job, export ATS-friendly PDFs, and track where you applied.

There is no app to run: the repo is a set of agent instructions (`AGENTS.md`), rules (`.agents/rules/`), skills (`.agents/skills/`), templates, and data files. It works with Claude Code and with any agent that reads `AGENTS.md`.

## What it does

1. **Profile**: builds a structured candidate profile from your resume.
2. **Review**: tells you what to keep, change, remove, and add in your resume.
3. **Improve**: rewrites the resume into a better general or stack-focused version.
4. **Search**: scans job boards, scores each job against your profile, and sorts results by score and by recency. Jobs already reviewed are skipped.
5. **Analyze**: gives an apply/skip verdict for a single posting with an eligibility check, requirements map, and red flags.
6. **Tailor**: produces a tailored resume, cover letter, and interview notes for a specific job.
7. **Export**: converts Markdown resumes to ATS-friendly PDFs.
8. **Track**: logs applications and follow-ups.

## Skills

| Skill | Use it to | Output |
|-------|-----------|--------|
| `resume-profile` | Build your profile from the resume in `personal/resume/` | `personal/profile.md` |
| `resume-review` | Review the resume against your profile | `personal/reviews/<date>-review.md` |
| `improve-resume` | Create an improved or stack-specific resume version | `personal/improved/` |
| `manage-boards` | Add, edit, or validate job boards | `data/boards.yml` |
| `job-search` | Search boards, score and rank jobs | `personal/shortlists/`, `personal/seen-jobs.md` |
| `analyze-job` | Analyze one posting against your profile | `personal/analyses/` |
| `tailor-resume` | Tailor resume and cover letter to a job | `personal/tailored/<company>-<role>/` |
| `export-resume` | Convert a Markdown resume to PDF | `.pdf` next to the source |
| `application-tracker` | Log applications and statuses | `personal/applications.md` |

## Use it yourself

1. Install [Claude Code](https://claude.com/claude-code) (or any agent that reads `AGENTS.md`).
2. Clone the repo, then set up the tooling:
   ```sh
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   mkdir -p personal/resume
   cp templates/config.example.yml personal/config.yml   # edit: country, regions, queries, salary target
   ```
3. Put your resume in `personal/resume/` and ask the agent: "Build my profile from my resume."

Everything you generate stays in `personal/`, which is gitignored. Nothing about you is stored in the tracked files.

## Quickstart

1. Clone the repo and open it with your agent (for example `claude`).
2. Put your resume in `personal/resume/` (PDF preferred; DOCX or Markdown also work).
3. Ask the agent, in order:
   - "Build my profile from my resume."
   - "Review my resume."
   - "Create an improved version of my resume."
   - "Search for jobs."
   - "Analyze this job: `<URL>`."
   - "Tailor my resume for `<URL>`."
   - "Export this resume to PDF."
   - "Log that I applied to `<company>`."

The agent asks for anything missing (target roles, location, salary, work authorization) and records it in your profile.

## PDF export setup

`export-resume` uses [WeasyPrint](https://weasyprint.org/), installed in a local virtual environment:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/md_to_pdf.py path/to/resume.md [output.pdf] [--a4]
```

WeasyPrint needs the Pango system library. Styling lives in `templates/resume.css`: single column, real text, standard fonts, no tables or images, at most 2 pages.

## Repository layout

| Path | Purpose |
|------|---------|
| `AGENTS.md` | Agent instructions and rules (canonical) |
| `CLAUDE.md` | Claude Code entry point; imports `AGENTS.md` |
| `.agents/rules/` | Repository rules by topic; `.claude/rules` is a symlink to it |
| `.agents/skills/` | Skills; `.claude/skills` is a symlink to it |
| `data/boards.yml` | Job boards list and `primary_regions` |
| `templates/` | Output templates and the resume PDF stylesheet |
| `scripts/` | Markdown-to-PDF converter |
| `personal/` | Your private data (gitignored) |

## Job boards

`data/boards.yml` holds the boards and the regions to prioritize (`primary_regions`). Each board has an `access` level that the agent respects:

- `public-fetch`: the agent can search it directly (for example through a public API or feed).
- `login-required` / `manual`: the agent does not bypass logins; paste the listings and it will score them.

Entries marked `seed` are starting suggestions; confirm, edit, or remove them. Add your own with the `manage-boards` skill.

## Search scripts

`scripts/search_boards.py` queries the public boards listed in `data/boards.yml`, filters by your region, drops jobs you have already seen, and prints a compact table, so the agent spends few tokens. `scripts/posting.py <url>` prints one posting in clean, trimmed form. Both read `personal/config.yml`. Sites that need a login or block automation (LinkedIn, Indeed, Workana, HireLATAM) are never searched by these scripts: paste the listing text instead.

**Optional: LinkedIn.** `scripts/linkedin_search.py` searches LinkedIn Jobs in a visible browser where you log in by hand (email or Google). It never sees or stores your password; the session lives in `personal/.browser-profile/` (gitignored). Setup: `.venv/bin/pip install -r requirements-linkedin.txt && .venv/bin/playwright install chromium`, then `.venv/bin/python scripts/linkedin_search.py --login`, then `.venv/bin/python scripts/linkedin_search.py`. It is read-only, low volume, and does not touch any login wall, checkpoint, or captcha: it waits (up to 3 minutes, window open) for you to finish it by hand, and stops if you do not. Otherwise just wait: the window closes by itself. **Automating LinkedIn goes against its terms of use and can get your account restricted: use it at your own risk.** Scores come from the title and company only. To have the `job-search` skill run it on every search, set `linkedin: {enabled: true, queries: 3}` in `personal/config.yml` (default: `false`).

## Responsible use

- Use public APIs and feeds at low volume and follow each site's terms. Board access notes in `data/boards.yml` were verified when written and may change.
- The agent never invents experience. Review every resume and cover letter before sending it, because you are responsible for what you submit.
- This project is not affiliated with any job board or employer.

## License

MIT. See `LICENSE`.

## Privacy

Everything under `personal/` is gitignored, and so are `.venv/` and exported PDFs. That includes your resume, profile, reviews, shortlists, tailored documents, and the application tracker. Do not put personal data anywhere else in the repo. Before making a fork public, check with `git ls-files` that no personal files are tracked.

## Principles

- **Honesty:** the agent never invents experience, skills, titles, dates, or metrics. It only reorders and rewords facts from your resume or confirmed by you, and flags gaps.
- **No login bypass:** boards that require login are handled with pasted listings.
- **Language:** repository documentation is in English. Resumes and cover letters follow the language of the target job.
