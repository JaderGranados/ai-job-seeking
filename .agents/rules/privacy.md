# Privacy

- Personal data lives only under `personal/` (resume, profile, reviews, shortlists, analyses, tailored documents, interview prep, application tracker, seen-jobs registry).
- Never put names, contact details, resume content, or employer-specific notes in tracked files (README, AGENTS.md, rules, skills, templates, `data/`).
- Never commit `personal/` (except its README), `.venv/`, or exported PDFs. Before suggesting a push, check `git ls-files` for stray personal files.
- Send only what a task needs to outside services (job-board APIs, GitHub). Never put the user's name, email, or resume text in a request URL, header, or payload.
- Reading the user's own public profile (for example GitHub repository names) is fine; say what was read and do not read private data.
