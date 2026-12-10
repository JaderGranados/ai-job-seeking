# AGENTS.md

Instructions for AI agents working in this repository.

## Purpose

This repo helps one job seeker:

1. Build a structured **profile** from their resume.
2. Get a **review** of the resume: what to keep, what to change, what to remove.
3. **Search** for jobs across a curated, growing list of job boards.
4. **Tailor** the resume and cover letter per job.
5. **Track** applications.

## Language rules

- All repository documentation, skills, templates, and code comments are written in **English**.
- Resume content and cover letters follow the language of the target job (English or Spanish). Ask if unclear.
- Chat replies may follow the user's language; files committed to the repo stay in English.

## Directory map

| Path | Purpose |
|------|---------|
| `.agents/skills/` | Skills (canonical location). `.claude/skills` is a symlink to it. |
| `data/boards.yml` | Job boards list. Edited via the `manage-boards` skill. |
| `templates/` | Output templates for profile, review, shortlist, job analysis, and the resume PDF stylesheet. |
| `scripts/` | `md_to_pdf.py`: Markdown-to-PDF converter. Needs `.venv/` (see `export-resume`). |
| `personal/` | **Private, gitignored.** Resume, profile, reviews, shortlists, tailored docs, tracker. |

## Workflow

Run skills in this order (each can be re-run independently):

1. `resume-profile` — reads `personal/resume/*` and writes `personal/profile.md`.
2. `resume-review` — writes `personal/reviews/<date>-review.md`.
3. `manage-boards` — maintain `data/boards.yml`.
4. `job-search` — writes `personal/shortlists/<date>-<query>.md` (sorted by score and by recency) and logs reviewed jobs in `personal/seen-jobs.md` to avoid repeats.
5. `analyze-job` — analyzes one posting against the profile; writes `personal/analyses/<company>-<role>.md`.
6. `improve-resume` — writes an improved resume (or a stack variant) to `personal/improved/`.
7. `tailor-resume` — writes to `personal/tailored/<company>-<role>/`.
8. `export-resume` — converts a Markdown resume to an ATS-friendly PDF (`scripts/md_to_pdf.py`, `templates/resume.css`).
9. `application-tracker` — updates `personal/applications.md`.

## Rules

- **Privacy:** Write personal data only under `personal/`. Never put names, contact details, or resume content in tracked files. Never commit `personal/`.
- **Honesty:** Never invent or inflate experience, skills, titles, dates, or metrics. Suggest rewording only of facts present in the resume or confirmed by the user. Flag gaps instead of papering over them.
- **Ask before assuming:** If target roles, location, salary, seniority, or work authorization are missing from the profile, ask the user and record the answers in `personal/profile.md`.
- **Sources:** Every job in a shortlist must include its URL and the board it came from. Do not fabricate listings; if a search returns nothing useful, say so.
- **Boards:** Respect each board's `access` field. For `login-required` or `manual` boards, ask the user to paste listings rather than trying to bypass logins or scrape aggressively.
- **Primary regions:** `data/boards.yml` defines `primary_regions` (currently `latam` and `colombia`). Prioritize jobs open to candidates in those regions and flag listings restricted to other regions.
- **Commits:** Only commit when the user asks.
- **Skill format:** Each skill is `.agents/skills/<name>/SKILL.md` with `name` and `description` frontmatter.
