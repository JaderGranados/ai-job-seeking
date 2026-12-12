@AGENTS.md

## Claude Code notes

- Rules live in `.agents/rules/` and `.claude/rules` is a symlink so Claude Code loads them; edit rules in `.agents/rules/` only.
- Skills live in `.agents/skills/`; `.claude/skills` is a symlink so Claude Code discovers them. Edit skills in `.agents/skills/` only.
- Use PDF reading (`Read` with `pages`) for resumes in `personal/resume/`.
- Use `WebSearch` / `WebFetch` for job boards marked `public-fetch` in `data/boards.yml`.
- Repository files must be written in English.
