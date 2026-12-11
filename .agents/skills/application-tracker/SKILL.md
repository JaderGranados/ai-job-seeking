---
name: application-tracker
description: Log job applications and update their status in personal/applications.md. Use when the user applies to a job, hears back, or asks for pipeline status or follow-ups.
---

# application-tracker

## Inputs
- `personal/applications.md` (create it with the table below if missing)
- Updates from the user: new application, status change, notes

## File format
```markdown
# Applications

| Date applied | Company | Role | Board | URL | Status | Next step | Notes |
|--------------|---------|------|-------|-----|--------|-----------|-------|
```

Allowed statuses: `saved`, `applied`, `screening`, `interview`, `offer`, `rejected`, `withdrawn`, `ghosted`, `closed` (no result, and the user did not say whether it was a rejection or no reply).

## Steps
1. Read the tracker. Match existing rows by company + role + URL before adding.
2. Add or update rows with the user's information. Use ISO dates (`YYYY-MM-DD`).
3. On "status" requests, summarize counts per status and list items needing action (e.g. `applied` for more than 7 days with no reply, upcoming interviews).
4. Suggest concrete next steps: follow-up message, interview prep using `personal/tailored/<company>-<role>/notes.md`.

## Output
- Updated `personal/applications.md`

## Rules
- Never mark a status the user did not report.
- Keep the file inside `personal/`.
