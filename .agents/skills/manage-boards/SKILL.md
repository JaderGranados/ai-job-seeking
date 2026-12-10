---
name: manage-boards
description: Add, edit, confirm, disable, or validate job boards in data/boards.yml. Use when the user wants to add a job board or review the boards list.
---

# manage-boards

## Inputs
- `data/boards.yml` (schema documented at the top of the file)
- A board name and/or URL from the user

## Steps
1. Read `data/boards.yml`. Check for an existing entry (match on name or domain) before adding.
2. For a new board, gather or infer: `name`, `url`, `search_url_template` (with `{query}` / `{location}`), `regions`, `languages`, `type`, `access`, `notes`.
3. Determine `access` by fetching the board's public search page:
   - Results load without login -> `public-fetch`
   - Login or blocking required -> `login-required` or `manual`
4. Add the entry with `status: confirmed` if the user supplied it, or `seed` if it is only a suggestion. Keep keys in the documented order and the file valid YAML.
5. On request, review the list: flag `seed` entries for confirmation, dead URLs, and duplicates. Set `status: disabled` instead of deleting unless the user asks for removal.
6. Report what changed.

## Output
- Updated `data/boards.yml`

## Rules
- Never store credentials or personal data in `boards.yml`.
- Do not mark a board `public-fetch` without actually verifying it.
