---
name: blast-radius
description: "Before a change lands, name what else it could break: every reference to what it edits or moves, in this repo, the other workspaces, ~/.claude, text pasted outside git and the live systems. Finds the one fact the change is safe because of and proves it. Read only. Use on its own whenever a change, diff, commit or PR edits, renames, moves or deletes a file, folder, path, name, id or property that already exists. Also when the user says \"blast radius\", \"/blast-radius\", \"what could this break\", \"what else does this touch\". Skip changes that only add new files."
---

# Blast radius: what else could this change break?

A diff shows the lines that changed. It does not show who depends on them. This skill finds those dependents and
says what each one costs the user if it breaks. Michelin stage M07 (the blast-radius skill).

Why it exists: a past rename could have switched off a safety guard with no error. A person found it by hand.

## Rules

- **Read only.** Never edit, move or delete anything. Report, and leave every fix to the user (rules.md rule 10).
- **Works in any workspace.** Name no live system from memory. Read `.claude/checkpoint-profile.md`, table
  "Live sources", in the workspace you are in. No profile → check local sources only, and say so in the reply.
- **One safety fact, not a list of maybes.** Find the single fact the change is safe because of. Prove it as far up
  the proof scale as is cheap, step 4 when you can.
- **Every risk has a cost** in the user's terms: leads, replies, meetings, hours, money or workspace quality.
- **Write plainly** (rules.md rule 6). Short sentences. Name the file and the line.

## Proof scale

Give each fact a step, and say where it stopped:
1. said so (a commit message, a doc or a person claims it)
2. pointed at the line (`file:line` that shows it)
3. walked the failure (traced, step by step, how it would break)
4. ran it (a command or test that shows the result)
5. reproduced it live (made it happen in the real system)

Read-only tools cap most facts at step 2 or 3. Say "proof step 3, not run" rather than claim more.

## Steps

1. **Read the change.** `git show --stat <commit>`, then the diff. List every existing path, name, id or
   property it edits, renames, moves or deletes. If it only adds new files and edits nothing that exists, the whole
   reply is this one line, on a line of its own, with nothing added to it and no sections after it:
   `Blast radius: nothing existing edited.` Stop there.
2. **Intent check.** Find what the change was meant to do: the build's spec, the project's `SCOPE.md` goal, or the
   task the commit names. Any effect the spec did not intend is a risk. No spec found → write "no intent check: no
   spec" and go on.
3. **Find every dependent.** For each item from step 1, search all of these:
   - this repo: full path, path ending and partial match. A guard or test that matches `hooks/x.py` or
     `endswith("x.py")` breaks when a folder name changes. Grep the old folder word on its own too.
   - other workspaces: the ones the profile lists, and the repos the copy job writes to (read its script to find
     them, for the rules repo its copy script). Copied text that names a moved path changes there on the
     next copy run.
   - `~/.claude`: hook commands in `~/.claude/settings.json`, and links in `~/.claude` that point into the repo.
   - text pasted outside git: the cloud environment's setup script, an n8n Code node, a scheduled task prompt.
     These keep the old text until a person pastes the new one. You cannot see them; name them anyway.
   - the live systems in the profile's Live sources table: an n8n workflow that reads a HubSpot property, a Slack
     channel id, a webhook URL.
4. **Ask why it is shaped this way.** Grep `DECREES.md`, `context.md` and `git log` for the item. Never read them
   whole. A decree can explain why a name must not move.
5. **Pick the safety fact and prove it.** Run the cheapest read-only check that lifts it to step 4.
6. **Write the reply.**

No second model. Do the checks yourself.

## The reply

1. **What it changes.** Include what the diff does not spell out, such as every file that matches a moved path.
2. **Intent.** What the spec meant to change, and any effect outside it. Or "no intent check: no spec".
3. **The one fact it is safe because of.** The fact, its proof step (1–5) and the proof. Or "unproven".
4. **Risks.** One item each: how it breaks, the `file:line` or id, its cost, how likely, and the check that
   catches it. Each risk names its file path, even if an earlier section already named it. Never "the guard"
   or "the script" alone.
5. **Cleared.** What was checked and why it is fine.
6. **Before you merge.** The single cheapest check that catches the real risk.

Use the same names every time, so the user can search past replies:
- the repos are "the rules repo", "the work repo" and "the consulting repo". Never the company name alone.
- pasted text is "the cloud setup script" or "the n8n Code node". The copy step is "the copy job".
- code that matches the end of a path is a "path ending" match. Use those two words, not "how the path ends".

If no profile was found, add a line under Cleared: "No checkpoint profile: live systems not checked."

## Example risk line

- The n8n workflow "Reply router" reads the HubSpot property `lead_source_detail`, which this change renames. The
  node gets an empty value with no error, so replies go unrouted. Cost: replies not answered, and the meetings they
  would book. Likely: the workflow runs every hour. Check: open the workflow's last run and read the field (step 4).
