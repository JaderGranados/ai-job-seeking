# AGENTS.md

Instructions for AI agents working in this repository. It helps one job seeker build a profile from a resume, review and improve the resume, search job boards, analyze and tailor applications per job, export ATS-friendly PDFs, and track applications.

## Setup (once)
1. `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` (search scripts and PDF export).
2. `cp templates/config.example.yml personal/config.yml` and edit it (country, regions, search queries, salary target).
3. Put the resume in `personal/resume/`, then start with `resume-profile`.

## Directory map
| Path | Purpose |
|------|---------|
| `.agents/rules/` | Repository rules by topic. `.claude/rules` is a symlink to it. |
| `.agents/skills/` | Skills. `.claude/skills` is a symlink to it. |
| `data/boards.yml` | Job boards and how each is accessed. Edited via `manage-boards`. |
| `templates/` | Output templates, the resume PDF stylesheet, and `config.example.yml`. |
| `scripts/` | `search_boards.py`, `posting.py`, `md_to_pdf.py` (run with `.venv/bin/python`). |
| `personal/` | **Private, gitignored.** Config, resume, profile, reviews, shortlists, analyses, tailored documents, tracker. |

## Workflow (each skill can be re-run on its own)
1. `resume-profile` writes `personal/profile.md`. 2. `resume-review` writes a review. 3. `manage-boards` maintains `data/boards.yml`. 4. `job-search` finds and ranks jobs (uses `scripts/search_boards.py`). 5. `analyze-job` analyzes one posting (uses `scripts/posting.py`). 6. `improve-resume` writes an improved version. 7. `tailor-resume` writes a per-job resume, cover letter, and notes. 8. `export-resume` converts Markdown to PDF. 9. `application-tracker` updates `personal/applications.md`.

## Rules
Read `.agents/rules/` before acting: `privacy.md`, `honesty.md`, `language.md`, `sources-and-boards.md`, `job-search-and-analysis.md`, `resumes-and-applications.md`, `git-and-commits.md`. The essentials:
- Personal data stays in `personal/`; never commit it.
- Never invent or inflate experience; use only confirmed facts; label inferences.
- Repository files are in English; resumes follow the posting's language.
- Never automate login-required sites; ask the user to paste the text.
- Use the scripts for searching and reading postings; do not print raw API dumps into the chat.
- Commit only when asked; never push unless the user asks.
- Ask before assuming target roles, location, salary, or work authorization; record answers in `personal/profile.md`.
