# 04 — Permissions

**What it does:** Says what Claude may do without asking, and what always asks you first.

**What goes in it:** A `README.md` that lists the allow, ask and deny rules in `~/.claude/settings.json`, and which hooks in `05-hooks/` ask you.

**Why this folder has only a README:** the rules live in `~/.claude/settings.json` on my machine, outside git, and they name my folders.

**Example (made up):**

```text
allow: Read, Grep, git status, git log
ask:   any write to 01-rules/ (05-hooks/delete-guard.py)
ask:   rm, git rm, a connector's delete tool
deny:  the same deletes in an agent run
```

**How to fill yours:** run Claude for a week and note every approval prompt you clicked without reading. Those are allows. Note every one you were glad you saw. Those stay asks.
