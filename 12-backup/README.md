# 12 — Backup

**What it does:** A daily copy of `~/.claude`, and a written recipe to rebuild it on a new machine.

**What goes in it:** A backup script that the session hooks run once a day, and a recipe file it rewrites with secrets removed.

**Why this folder has only a README:** the backup holds transcripts and secrets, and the recipe names my accounts.

**Example (made up):**

```text
~/backups/claude/claude-2026-12-10.tgz   (newest 14 kept, never committed)
12-backup/setup-recipe.md                (committed, secrets removed)
```

**How to fill yours:** first list what you would lose if your laptop died today. Back up that, and keep the archive outside git.
