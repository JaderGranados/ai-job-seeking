# ai-job-seeking

An AI-agent-driven toolkit for job hunting. Drop in your resume and the agent will:

1. Build a structured **profile** of you.
2. **Review** your resume: what to keep, change, remove, and add.
3. **Search** a curated, growing list of job boards and score matches against your profile.
4. **Improve** your resume into a better general or stack-focused version.
5. **Tailor** your resume and cover letter per job (English or Spanish).
6. **Track** your applications.

No code to install: it is a set of agent instructions (`AGENTS.md`), skills (`.agents/skills/`), templates, and data files. Works with Claude Code and any agent that reads `AGENTS.md`.

## Quickstart

1. Put your resume in `personal/resume/` (PDF preferred).
2. Open the repo with your agent (e.g. `claude`) and ask:
   - "Build my profile from my resume." (`resume-profile`)
   - "Review my resume." (`resume-review`)
   - "Add <board> to my boards list." (`manage-boards`)
   - "Analyze this job: <URL>." (`analyze-job`)
   - "Create an improved version of my resume." (`improve-resume`)
   - "Export this resume to PDF." (`export-resume`)
   - "Search for jobs." (`job-search`)
   - "Tailor my resume for <job URL>." (`tailor-resume`)
   - "Log that I applied to <company>." (`application-tracker`)

## Layout

| Path | Purpose |
|------|---------|
| `AGENTS.md` | Agent instructions and rules |
| `CLAUDE.md` | Claude Code entry point (imports `AGENTS.md`) |
| `.agents/skills/` | Skills; `.claude/skills` symlinks here |
| `data/boards.yml` | Job boards list (grows over time) |
| `templates/` | Output templates and the resume PDF stylesheet |
| `scripts/` | Markdown-to-PDF converter (WeasyPrint, installed in a local `.venv`) |
| `personal/` | Your private data (gitignored) |

## Privacy

Everything under `personal/` is gitignored. Do not put personal data anywhere else in the repo.

## Boards

`data/boards.yml` ships with a few `seed` boards. Confirm, edit, or remove them, and add your own with the `manage-boards` skill.
