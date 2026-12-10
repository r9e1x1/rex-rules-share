# Claude Code rules and skills

My Claude Code setup, written for someone strong on business logic and new to code. It has the same 13 parts as
my private copy. Personal values are left blank for you to fill, with one line on how I found mine.

## The 13 parts

| # | Folder | What it does | Here |
|---|---|---|---|
| 00 | `00-michelin/` | Ten stages every build goes through | README and example |
| 01 | `01-rules/` | How Claude works with you: `rules.md` (16 rules), `voice.md`, `persona.md`, `workspace.md` | Full; voice and persona are blanks |
| 02 | `02-skills/` | Commands Claude can run, listed below | Full |
| 03 | `03-connectors/` | Which outside systems Claude can read and write | Notes |
| 04 | `04-permissions/` | What Claude may do without asking | README and example |
| 05 | `05-hooks/` | Scripts Claude Code runs before a tool call: `delete-guard.py` asks before any delete | Full, with tests |
| 06 | `06-mods/` | Changes to Claude Code's own screen: `calm` hides tool rows | Full |
| 07 | `07-scripts/` | Programs around Claude: a build loop, a copy job, a cloud setup | README and example |
| 08 | `08-tests/` | Tests that cover the whole repo | README and example |
| 09 | `09-memory/` | Facts Claude reuses instead of working out again | README and example |
| 10 | `10-subagents/` | Named helper agents | README and example |
| 11 | `11-scheduled/` | Routines that run on a timer in the cloud | README and example |
| 12 | `12-backup/` | A daily copy of `~/.claude` and the recipe to rebuild it | README and example |

## The blanks

`01-rules/voice.md` and `01-rules/persona.md` keep my sections and leave my answers out. Every blank has three lines:

```markdown
**Tone toward the team:** ___
How I found mine: the lines I deleted from Claude's drafts of my weekly retro, two weeks in a row.
How to find yours: send 2 team posts Claude drafted, keep a copy of what you cut, and write down the pattern.
```

Mechanisms stay as written: the 200-word reply budget, the hooks, the file layout. Lists from outside research
stay too, like the banned AI words in `voice.md` section 6.

## The skills

| Skill | What it does |
|---|---|
| `ponytail` | Six checks before building anything: does it need to exist, do we have it, can one small change do it |
| `grill-me` | Interviews you one round of numbered questions at a time, before a spec or plan |
| `to-spec` | Turns what was decided into a build spec: problem, design, build order, cost |
| `to-tickets` | Slices a spec into ordered steps, each with a check and what blocks it |
| `n8n-tests` | Proves an n8n workflow makes the decisions you would, before and after every change |
| `blast-radius` | Before a change lands, names everything else it could break |
| `review-prs` | A daily review of agent pull requests: the same 7 items for each one |
| `checkpoint` | Writes the session down: status, open questions, tasks, rulings, and a commit |
| `maintainer` | Keeps one live build working: find a fix, prove it on past runs, send one review card |
| `teach` | Teaches you a new skill or concept, inside your own workspace |

## Install

1. Fork this repo, then clone your fork.
2. Copy `01-rules/rules.md` into `~/.claude/CLAUDE.md`, or add a line there that imports it:
   `@~/path/to/your-fork/01-rules/rules.md`
3. Fill the blanks in `01-rules/persona.md` and `01-rules/voice.md`, then import them the same way.
4. Copy `01-rules/workspace.md` into your work repo's `CLAUDE.md`, or import it.
5. Copy the skills you want into `~/.claude/skills/` (one folder per skill).
6. Read each rule and change it. They were written for one person.

## Updates

This repo is a cleaned copy of a private repo. It is updated by hand when I ask for it.
