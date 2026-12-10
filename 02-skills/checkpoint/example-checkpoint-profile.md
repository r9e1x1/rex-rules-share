# Checkpoint profile — example

Copy to `.claude/checkpoint-profile.md` at your workspace root and change the values. Every value below is
made up. A row you leave out means that step writes nothing for it.

## Projects

- One project = one folder under `projects/<name>/`.
- No-project files sit at the repo root: `QUESTIONS.md` (capped at 10 rows), `TASKS.md`.

## Files

| Record | File |
|---|---|
| status | `SCOPE.md` |
| questions | `QUESTIONS.md` |
| tasks | `TASKS.md` |
| done tasks | `TASKS-done.md` |
| rulings | `DECISIONS.md` (root) |
| session log | `context.md` |
| lasting facts | `notes/` — IDs and settings → `notes/reference/`, how-to → `notes/guides/` |
| gotchas | `notes/gotchas.md` |
| build spec | `<topic>-buildspec.md` |
| build steps | `BUILD.md` |
| index | `notes/index.md` (written by the graph command, never committed) |

## Ids

| Record | Shape | Count across |
|---|---|---|
| question / ruling | `C-<PROJ>-NNN` | `QUESTIONS.md`, `DECISIONS.md` |
| task | `T-<PROJ>-NNN` | `TASKS.md`, `TASKS-done.md` |

## Formats

- Status tags: ⚪ PLANNED · 🟡 BUILDING · 🟢 LIVE · ⚫ CLOSED
- Session log entry: `## YYYY-MM-DD — <title>`, then bullets, then a `Verified:` line.
- Ruling: `### C-<PROJ>-NNN — <question>`, then `Ruling:`, `Why:`, `Revisit if:`.
- Cost units: hours, customer replies, money, workspace quality.

## Live sources

| Source | Check with | Id looks like |
|---|---|---|
| n8n | n8n MCP `search_workflows` (list only) | `aBcDeFgHiJkLmNoP` |
| HubSpot | HubSpot MCP `search_crm_objects` | numeric record id |
| Code repo | `git log`, `gh pr list` | commit sha, PR number |
| Client files | `ls ~/ClientFiles/<project>/` | dated batch folder |
| Team usage | check by hand | — |

## Other workspaces

- `~/Documents/side-projects` (searched in the Step 1 sweep, never written)

## Skip paths

- `.claude/worktrees/`, `_archive/`, `node_modules/`

## Git

- Branch: `main`. Push without asking unless a stop fires.
- Never commit: `.env`, `*.csv` exports, rendered `.pdf`.
- Privacy: no customer or applicant names in a commit. Staff first names are fine.

## Graph

- Graph command: `python3 ~/bin/notes-graph.py` (prints files, links, isolated, rulings; `--orphans` lists
  unlinked files)
- Embed command: none
- Graph artifact: none

## Report levels

Project → Root → Notes (narrowest first)
