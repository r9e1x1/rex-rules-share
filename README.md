# Claude Code rules and skills

Working rules and skills for Claude Code, written for a user who is strong on business logic and new to code.
Fork it and edit everything to fit you.

## What is here

| Folder | What it is |
|---|---|
| `rules/rules.md` | Global rules: skeptical by default, certainty tags, plan first, plain writing, never delete, test first. |
| `rules/workspace.md` | How a work repo is laid out: projects, tasks, open questions, decisions. The skills read and write these files. |
| `skills/` | Claude Code skills. Each folder has a `SKILL.md`. |
| `hooks/delete-guard.py` | A hook that stops Claude from deleting files. |
| `mods/calm/` | A small Claude Code plugin. |
| `connectors/` | Notes on MCP connectors. |

## Install

1. Fork this repo, then clone your fork.
2. Copy `rules/rules.md` into `~/.claude/CLAUDE.md`, or add a line there that imports it:
   `@~/path/to/your-fork/rules/rules.md`
3. Copy `rules/workspace.md` into your work repo's `CLAUDE.md`, or import it the same way.
4. Copy the skills you want into `~/.claude/skills/` (one folder per skill).
5. Read each rule and change it. They were written for one person.

## Updates

This repo is a cleaned copy of a private repo. It is updated by hand from time to time.
