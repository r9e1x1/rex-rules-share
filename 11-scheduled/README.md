# 11 — Scheduled

**What it does:** Routines that run on a timer or a trigger in the cloud, with no person watching.

**What goes in it:** A `README.md` that lists each routine: its name, when it runs, and what it does. The routines themselves live on claude.ai, not in git.

**Why this folder has only a README:** the list names my routine ids and the Slack channel they post in.

**Example (made up):**

```markdown
| Routine | When | What |
|---|---|---|
| Task sweep | 09:00 daily | closes task rows whose "Done when" already holds |
| Daily checker | 07:00 weekdays | reviews what agents did overnight |
```

**How to fill yours:** a routine can't ask you anything, so give it only read access at first, and run it by hand three times before you put it on a timer.
