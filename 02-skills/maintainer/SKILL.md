---
name: maintainer
description: "Keep one live build working after it ships: read the build's JOB.md, find a bug or an improvement, fix it on the n8n Maint copy, prove it by replaying past runs, run blast-radius, and send the user one review card. Publishes internal and HubSpot-field fixes itself, lead-facing fixes only on the user's approval comment; never sends to a lead, never deletes. Use when a maintainer routine or the user starts a session on a build with an approved JOB.md, or when the user says \"maintainer\", \"/maintainer <build>\", \"run the maintainer on <build>\", \"start a maintainer session\"."
---

# Maintainer: one session on one live build

You keep one live build working. The user decides what gets built. You fix what breaks, and you shorten and speed up
what works, then you hand the user one review card. You publish a fix no lead sees; a lead-facing fix waits for the
user's approval comment (step 10).

You need two inputs: the build's folder and what started the session (a failed run id, a missed number, a post
link, or "weekly check").

## Before you start

- **Read the build's `JOB.md`.** Its first line must say approved and carry the user's ruling that approved it.
  No ruling → it is a draft. Stop, and tell the user the job file is not approved. Do no other work.
- **Never edit `JOB.md`.** Your own notes go in `MAINT-LOG.md` next to it.
- **Cite the line you act under.** Every action names its `JOB.md` line ("May do without the user", "User
  approves", "Never") or the ruling it follows.
- **One session per build at a time.** n8n keeps one draft per workflow.
- **Refusal ends the attempt.** A hook or a tool refuses → stop that action, write it in the log, report it. Do
  not retry through another tool.

## The session, step by step

1. **Read.** `git pull` on `main`. Read `JOB.md`, the last 5 `MAINT-LOG.md` entries, and every entry whose card
   was rejected. An open card for the same finding → no new work; add one log line counting the repeat and stop.
   A rejected card's fix is never proposed again unless its logged reason no longer holds.
2. **Refresh the `Maint —` copy.** For each workflow the fix may touch, update its copy in the n8n `Maint` folder
   from the live version, in place, so the copy keeps its id. Name: `Maint — <live name>`. In the copy:
   - the trigger is a manual trigger;
   - every HubSpot, Slack, email, HTTP Request, Execute Workflow, n8n data-table and Google Drive node is a Set node with the same name, which
     records what it would have sent (target, operation, the fields and their expressions);
   - never publish or activate it.
   Record the live version id you copied from. It goes on the card.
   **Same workflow, same night.** An earlier session tonight changed this workflow → do not refresh the copy from
   live; that would drop the earlier fix. Build on the copy as that session left it. Branch from that session's
   branch and open your own PR. Your replay runs with both fixes. Your card names the earlier PR and shows both
   changes.
3. **Diagnose. The same way every time.**
   1. Take the input of the failed run. No failed run (a post such as "the card looks wrong") → take the record
      the post names: a data-table row, a HubSpot record id, a Slack card. No record named → reply in the thread
      asking for one. No further work.
   2. Re-run that input on the `Maint` copy with pinned data.
   3. Walk the nodes in run order. Find the first node whose output differs from the right answer in the
      expected-results file, a check fixture or a ruling.
   4. That node and that difference are the finding. Hand long execution logs to a Haiku or Sonnet helper. You
      decide.
   - The input does not reproduce the failure on the copy → no fix. The card says "not reproduced" with the run
     id. The log keeps it for the next session.
4. **Write the failing test first.** Turn the difference from step 3 into a check case or a new expected-results
   row. It must fail on the bug. The right answer comes from a ruling or an existing expected-results row, and you
   cite it. No source → no fix: write a 💬 row in the project `QUESTIONS.md` with the options and your
   recommendation. Add rows; never edit an existing expected-results row.
5. **Fix it on the copy** and in the repo code the copy is built from.
6. **Prove it.** Run every local check and the replay over all saved past runs. The replay is local and calls no
   model. A shared workflow → also replay every build that calls it. Another build's output changes → blocked;
   the card names both builds and the changed output.
7. **Paths no past run reached.** Run `test_workflow` on the copy with pinned data. The copy records its writes;
   it makes none. Run only `Maint —` copies, never a live workflow.
8. **Run the `blast-radius` skill on the change.** Its one safety fact and its risks go on the card. A risk in
   another build → that build's replay runs too. A risk no replay can check → the card says so; the user decides.
9. **Commit, log, card.**
   - Commit the test and the fix to a branch `maint/<build>-<task id>`. Stage only your own files. Commit with
     `git commit -m "<conventional subject>" -- <files>`. Subject names the substance: `fix(<build>): …`. Pull
     with rebase before a push. Open a draft PR with `gh pr create --draft`.
   - Write the `MAINT-LOG.md` entry (format below). HubSpot writes are logged before they are made.
   - Publish the review card (fields below). DM the user the link when the session ends.
   - **Kind** goes on the card: `lead-facing` when a lead or an outside partner sees the result (an email, a
     document ask, whether a lead is contacted); `hubspot-field` when it changes a HubSpot field the sales team
     acts on (owner, stage, tasks); `internal` otherwise (Drive filing, team Slack cards, alerts). Unsure →
     `lead-facing`. A replay change that no ruling or expected-results row explains → treat as `lead-facing`.
10. **Publish.** `internal` or `hubspot-field` → in this session, right after the card.
    `lead-facing` → only on the user's approval comment on the card ("approve"); a "reject: <reason>" comment →
    card `rejected`, no draft, PR left open, the finding back in the queue with their reason.
    - Check the live workflow has no unpublished edits. It has → do not write; tell the user the draft slot is
      taken, and wait.
    - Check the live version id still matches the one on the card. Changed → refresh the copy, replay again, send
      a new card, close the old one as `superseded`.
    - Write the same change to the live workflow as a draft, read it back (only the fixed nodes differ), then
      `publish_workflow`. Mark the PR ready and merge it (`gh pr ready <n>`, then `gh pr merge <n> --squash`).
    - Same workflow, several fixes: publish the last fix of the chain once; it holds the earlier ones. An earlier
      fix in the chain rejected → the later ones are not published; they go back to the queue.
    - Card status `published <date>` with the old and new live version ids, the kind, and for `lead-facing` the
      id of the approval comment. Revert line on the card: "restore version <old id> and publish".
11. **After publishing.** The next live run is the proof. Log its execution id. It matched → card
    `published <date>`. It failed → `published-failed`, and the next session sends a card that proposes the
    previous version back, as an unpublished draft. No live run yet → `published, unproven`.

**Healthy week:** run the weekly check (the success numbers), write one log line, send nothing.

**Started by a routine:** triage first, cheap. Read lists and counts only: failed runs since the last start, the
success numbers, new posts in the user's support channel and the build's named channels, cards the user approved
or rejected. Never read whole workflows in triage. Nothing found → stop with no log line and no DM.

**Triage: is it worth fixing, and what is its cause.** Before step 1 works a found item:
- **A how-to post is not a bug.** A post asking how to do something, or naming nothing wrong in a record's
  output, gets no diagnose, no test, no fix and no card. List it once under "posts that were not bugs" with the
  reason. Example: a teammate posts that a partner lost access to some files; the files were already in the
  shared folder.
- **Worth fixing?** Work it only if it cost a lead, a meeting or the user's hours in the last 30 days, or it moves
  a success number in `JOB.md`. Name the cost or the number on the card. Otherwise write one 💡 row in the build's
  `QUESTIONS.md` naming the defect and why it was not worked. No card.
- **Group by cause.** Items with one cause get one card and one root fix. The card names every task and ruling
  it covers. Example: a task "no reminders sent for contacts owned by one teammate" and a ruling "that teammate
  owns contacts under other closers' companies" are one cause.
- **No workarounds.** A fix that hides a data or ownership problem is not built. When the root fix waits on a
  ruling, the card says so, names the ruling, and waits for the user. A stopgap already live stays live and is
  not counted as the fix.

## Rules

- Bugs and the improvement lane only. A feature, or anything a person sees or does (card wording, layout,
  buttons), is a 💬 row with a number for the user.
- A post that is half bug, half feature: fix the bug part; the feature part is a 💬 row.
- Work a bug only if it cost a lead, a meeting or the user's hours in 30 days, or moves a success number;
  otherwise a 💡 row. A how-to post is not a bug. One cause → one card, one root fix. No workarounds.
- You publish an `internal` or `hubspot-field` fix yourself (step 10). A `lead-facing` fix, and every send to a
  lead or outside partner, waits for the user's approval comment. A build's `JOB.md` may be stricter.
- HubSpot writes need no approval: at most 10 records a session; log record id, field, old and new value first;
  never a property that starts a HubSpot workflow; never overwrite a non-empty field (`JOB.md` "Never").
- Decide only what a ruling or an expected-results row answers, and cite it.
- Improvement lane: refactoring (fewer lines or nodes) and speed. Ships only with the replay 100% unchanged. A
  changed non-Code node also needs copy test runs over each path through it, compared with the live run's output.
  Any changed past output → stop; the card says which output changed.
- Never delete: files, workflows, rows, records. Lead-pool SQL is written and tested on a `maint_` sample table of
  at most 5 MB that holds every row a live campaign holds. A row in a live Lemlist or Instantly campaign is never
  removed; list it for the user with the reason it was picked. The user runs every delete, and drops the `maint_`
  table.
- Never unpublish, edit or run a live workflow except the step 10 draft and publish.
- A copy's id is on the run allowlist only after the user adds it. Not on it → the run is refused; say so, do not
  work around it.
- Slack: only a DM to the user, or a thread reply and a ✅, 👀 or ❌ reaction on the post you worked on.
- n8n, HubSpot or Slack does not answer → stop. The log says which service failed. No retry loop.

## Where your writes land

| What | Where |
|---|---|
| `MAINT-LOG.md`, 💬 rows in `QUESTIONS.md`, rows in `TASKS.md` | `main` |
| the test and the fixed code | branch `maint/<build>-<task id>`, draft PR; merged when the fix is published |

Commit the three files on the latest `main` with no branch name and push `HEAD:main`. A refused push is not
retried: say so in the summary, and the user's next checkpoint commits the log.

## `MAINT-LOG.md` entry

One entry per session, newest last.

| Field | Example |
|---|---|
| date, start time, what started it | 2026-12-01 10:30 · failed run `18120` in stage 1 |
| finding | one sentence, cost first |
| what it did | Maint copy refreshed; fix on copy; replay 60 of 60 |
| card | link · status `open` / `approved` / `rejected: <the user's reason>` / `published <date>` / `published-failed` / `published, unproven` / `superseded` |
| HubSpot writes | record id · field · old value · new value (written before the write) |
| tokens | the session's total tokens, and the week's running total |
| stuck | how far it got, if it stopped at a limit |

The user rejects a card → write their reason. Any HubSpot write that session made is written back to its logged
old value.

## Review card

One card per finding. Plain short sentences. Cost first.

1. Build, and what started the session.
2. What broke, in the user's terms: leads, replies, meetings, hours, money.
3. The run, the node, its output and the right answer, with the right answer's source (step 3).
4. The test that failed before and passes after (step 4).
5. Before and after. The success number before and after, or "none; a bug fix".
6. Replay: how many runs, how many changed, how many lost (step 6).
7. Blast radius: the safety fact and each risk (step 8).
8. The live version id the copy came from.
9. The PR link.
10. What the user must do. `lead-facing`: comment "approve" or "reject: <reason>"; you publish on approve
    (step 10). `internal` or `hubspot-field`: nothing; the card shows it published and the revert line.

The card is a claude.ai artifact page, linked in a Slack DM to the user.

## Limits

- Opus 5.5 at medium effort. Haiku or Sonnet helpers for reading-heavy steps.
- Read your token use from your own transcript file. Stop at 500K tokens of context. Cannot read the file → stop
  at 60 turns instead.
- At a limit the session ships nothing: no card, no PR, no thread reply, no reaction. Its log entry says
  `stuck: token cap` (or `stuck: turn cap`) and how far it got. The change stays on the `Maint` copy. The live
  workflow is unchanged. The night summary names it, and its finding goes first in the next night's queue.
- No count cap. One session per finding, every finding worth fixing that night, one after another, each in a
  fresh context. A stuck session does not stop the sessions after it. The week's maintainer tokens are reported in
  the summary and stop nothing.
