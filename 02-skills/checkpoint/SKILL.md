---
name: checkpoint
description: Write down what just happened so nothing is lost — verifies status claims against the live systems, then updates each touched project's status file, open questions and session log, reconciles every other file in the folder that carries a status, registers any report or deck the session produced, promotes lasting facts, files follow-ups as tasks, and records rulings. Works in any workspace — the workspace's `.claude/checkpoint-profile.md` names its files and live sources; a workspace without one gets five questions and a new profile. Handles a session that touched several projects. Use whenever the user says "checkpoint", "checkpoint this", "save where we are", "write this down", "record this", or at the end of a working session. Also use before context is about to run out, before switching projects, and after anything ships, breaks, or gets decided.
---

# Checkpoint

The user says "checkpoint" and you write the session down. They never pick the file — you do, across nine steps.

## Step 0 — read the profile

Read `.claude/checkpoint-profile.md` at the workspace root (the folder that holds `.git`). It names, for this
workspace: the project folder shape, the file for each record (status, questions, tasks, done tasks, rulings,
session log, lasting facts, build spec, build steps), the id shapes, the entry formats, the live sources, the
git rules, the graph command and the report levels. **Every "the profile's X" below means the row for X in
that file.** A row the profile does not have → that step writes nothing for it, and says so in `Verified`.
`example-checkpoint-profile.md` in this skill's folder shows the shape, with made-up values.

### No profile yet

Ask the user these five, in one message, then write `.claude/checkpoint-profile.md` from their answers and the
folder's own files (read its `CLAUDE.md` and three existing project folders first; propose, don't interview):

1. What is one project here, and where do its files sit?
2. Where do open questions, tasks and rulings go? (Propose: `SCOPE.md`, `QUESTIONS.md`, `TASKS.md` +
   `TASKS-done.md`, `DECISIONS.md` per project.)
3. Where do lasting facts go — things true beyond one project?
4. Which live systems does work here touch (n8n, HubSpot, a code repo, a client-files folder…)?
5. Commit and push: which branch, and anything that must never reach git?

Never block on the answers. Unanswered → write the proposal as the profile, mark it `draft — unconfirmed`,
and run the checkpoint with it.

## Global rules

These apply in every step. Anything under a `## Step` heading applies to that step only.

- **Run all nine steps, in order, every time.** A step with nothing to write still runs. Its result goes in
  the `Verified` line of the session log (Step 5), not in the chat report.
- **Never write a status you did not check this session.** If it can't be checked, mark it unverified with a
  date — don't let it read as verified.
- **The live system always wins.** When a file and the live system disagree, the file is wrong. Fix the file.
  When a ruling disagrees with the live system, flag it to the user.
- **Look it up before you ask.** Order: infer from what you have → grep the workspace → ask the user. Ask last.
- **Never invent a date or a rationale.** Recover the date with `git log -S`. If you don't know why something
  was chosen, write what happened without the why.
- **One line and a pointer.** The status, questions and tasks files each take one line per item. The
  reasoning goes to the session log.
- **Decisions and gotchas, not narration.** "Chose X over Y because Z" is worth keeping. "Worked on the
  workflow" is not.
- **Grep the rulings file and the session log. Never read either whole.** Both are history and both are long.
- **Git tracks masters, not renders.** Per the profile's git rules.
- **Skip the profile's "skip" paths in every search.** A worktree copy holds old rows that look current.

## Where things go

Open items live with the project. The profile's "no project" column, if it has one, holds only what belongs
to no project. Its capped files (a row limit in the profile) take no row when full: name the two rows
competing for the place and let the user pick.

## Ids

One rule for every record. It is the fix for duplicate ids.

- **Next id = max across every file the profile's Ids table lists for that record, + 1.** A ruled question
  leaves the questions file for the rulings file. A finished task leaves the tasks file for the done file.
  Counting one file reissues the ids that left.
- **Count records, never mentions.** Rows and ruling headings cite other ids in their text. Anchor the pattern
  to the record's own shape:

  ```bash
  grep -hoE '^\| *\*{0,2}T-ABC-[0-9]+' <project>/TASKS.md <project>/TASKS-done.md    # task rows
  grep -hoE '^\| *C-ABC-[0-9]+' <project>/QUESTIONS.md                               # question rows
  grep -hoE '^#{2,3} *C-ABC-[0-9]+' DECISIONS.md                                     # ruling headings
  ```

- **`<PROJ>` is the prefix the project already uses.** Read it off an existing row. A project with no rows yet
  takes a short upper-case prefix from its folder name; grep the rulings files to confirm no other project
  uses it.
- **Re-grep the id right before the write.** Two sessions in one tree can take the same number. Key any edit
  to an existing record on its full row or heading, never the id alone.

## Before you start

Work out which projects this session touched — working directory, files touched, `git status`. Usually one.
A session that started from a cross-project review is often several.

| | Steps | Run |
|---|---|---|
| **Per-project** | 1 verify · 2 status · 3 other files · 4 questions · 5 session log | once per project touched |
| **Global** | 6 lasting facts + graph · 7 tasks · 8 rulings · 9 commit | once, at the end |

For each project, read its status, questions and tasks files. Do not read the session log unless you need to
match formatting.

If a project is ambiguous, ask. Do not guess and write to the wrong one.

---

## Step 1 — check reality

Check every claim this checkpoint is about to write, for this project, against the profile's live sources.
Then sweep the project's open records (below).
Use each source's "check with" column. A source marked "check by hand" → mark the claim unverified with a date.

- Does each id the docs name still exist? Is its on/off state what the doc claims? Does its name still
  match? A `[Deprecated]` prefix means the doc points at a superseded build.
- Never pull a whole workflow's JSON for a status check. It fills the context window. List calls only.
- **Local** — every path the doc names still exists. `git log` commits since the session log was last
  touched are work never written down.
- **Subagent reports** — check the IDs, flags and counts yourself. A "couldn't determine" field becomes a 👁
  in Step 8. An agent that never returned is not done.
- **Status vs open questions** — ⚪ PLANNED or 🟡 BUILDING with nine 💬 rows open is still deciding. Add
  "still deciding, N open" to the status, or rule the rows in Step 8.
- **Before writing "unconfirmed"**, grep for the claim. It often sits as evidence inside another row:

  ```bash
  grep -niE "<artifact|claim>" <the project's questions, tasks and session-log files> <the rulings file>
  ```

### Stamp what you verified

Write the check into the status line so a reader can judge its age. Name the id and the date, never a version
number — versions change on every edit and the status file goes stale with them:

```markdown
**Status:** 🟢 LIVE — n8n `<workflow-id>` active (checked 2026-07-30)
```

Some claims cannot be checked programmatically — "Sam is using the dashboard", "the support team is happy with the format":

```markdown
**Status:** 🟢 LIVE — *unverified since 2026-07-14 (needs a human to confirm)*
```

If a check fails, fix the doc now. Do not note the discrepancy and move on.

### Sweep the project's open records

The checks above cover what this checkpoint writes. This sweep covers what is already written and has gone
stale since. Run it for every project touched, even one this session barely changed. A row is stale when the
live system contradicts it. Age alone never makes a row stale.

**What to sweep.** In the project: every open row in the tasks file, every status line in the status file,
every unticked box in the build-steps file, and the build spec's design where a ruling since contradicts it.
Pull the live objects each one names — ids in the shapes the profile's Live sources table gives. Check each
with that source's tool. A row naming no live object → check it against the local sources (paths, repo git
log, client-file batches) the profile lists.

**Give each one a verdict and act on it.**

| Verdict | When | Action |
|---|---|---|
| `current` | live state matches | nothing |
| `done` | the `Done when` already holds live | close it (Step 7): move to the done-tasks file with the evidence |
| `partly-done` | one part holds, another does not | rewrite the row in place to the part still open |
| `open-rewrite` | still open, but the row describes the live object wrongly (a poll that is now a webhook, a renamed workflow) | rewrite the description; keep the id |
| `obsolete` | the object it acts on is off, archived or gone, so `Done when` can never hold | move to the done-tasks file as `obsolete: <evidence>` |
| `conflict` | another project's open row acts on the same exact object in a way that breaks this one | change neither; a 💬 to the user in Step 8 naming both ids |
| `scope-stale` | a status line the live system contradicts (on/off, archived, id, name, count), or one carrying a version number |
| `scope-current` | every status claim matches live | nothing; stamp the date if the line has none |

A workflow id that a search by id and by name does not return counts as gone (archived or deleted). rewrite it per **Stamp what you verified**: id and date, no version |

**Search every other project for each object you checked.** Grep the exact id, property internal name or
option value across every tasks and status file in this workspace and in the profile's Other workspaces,
skipping the profile's skip paths. A hit in another project is where a `conflict` shows up. It is also how a
row closed here clears an `After` cell elsewhere. Exact strings only: a row that names the object in plain
words is missed, so the rewrite of any row you touch names the exact object (Step 7).

**Client files.** A row that waits on files from the client (its `Task` or `Done when` asks for a file, a
sheet, numbers or a reply) → list every batch folder in the profile's client-files source for that project and
check each against the row. Do not filter by date: a row edited after a batch arrived can still miss it. When
you need a row's last edit date, use `git log -1 --format=%cs -G '<row id>' -- <tasks file>` (`-G` finds the
last change to a line holding the id; `-S` finds only when the id first appeared).

**What counts as a status claim.** Any fact the status file states about a live object: on/off, archived,
id, name, a count ("the folder holds 11 workflows"), a version. Status files carry no version numbers (see
**Stamp what you verified**), so a version number in one is `scope-stale` on sight — rewrite it to id and date.
No tool call is needed to read a version.

**A source marked "check by hand"** cannot settle a row alone. Judge from the other evidence if it settles it,
and add `(by hand)` to the verdict's line in the report. Otherwise leave the row and count it in `Verified`.

**The same work in two projects** (another project's open row asks for the same change, without breaking this
one) is not a conflict. Leave both rows, add `same as <other id>` to each `Task` cell, and raise them in Step 8
as a fold candidate.

**Record it.** In `Verified`: `live sweep: N checked · N current · N done · N partly · N rewritten · N
obsolete · N conflict · N by hand`. Each change also appears in the report under `Changed:`.

### Adding a live source

The session used a live system the profile does not list → add a row to the profile's Live sources table now
(source · check with · id looks like), and name it in the report under `Changed:`.

---

## Step 2 — the status file

The profile's status file answers "where does this stand right now?" It is overwritten, never appended.

- Update the status tag (the profile's status tags).
- Update key params, IDs and paths if they moved, using what Step 1 returned.
- Delete anything no longer true. Superseded detail goes to the session log.
- 🟢 LIVE means shipped and maintained, not finished. Only ⚫ CLOSED means no future work expected.
- No status file? Create one — goal, status, key params, owner.

### Register what the session produced

Every report, deck, HTML or PDF that landed in the folder gets a row. One line each.

```markdown
## Deliverables

| Artifact | Answers | Period | For | Sent? |
|---|---|---|---|---|
| `july-funnel-by-source.html` | where July's leads came from, by source | Jul 2026 | growth team | ✅ 2026-08-01 |
```

- **This table is the one part of the status file that accumulates.** A shipped artifact is a fact about the
  past, not state. Rows leave only when the artifact does, and then the row moves to the session log.
- `Sent?` cannot be reconstructed later. If the Step 1 grep did not settle it, ask in Step 8.
- A `Period` of "none" is a finding. An undated artifact goes out of date with no sign. Raise it as a 👁
  rather than leaving the cell blank.
- Classify each artifact against the profile's git rules and act on it now:
  - **Master** (hand-authored `.md` / `.html`) → it must be tracked. If `git status` shows it untracked,
    it gets staged in Step 9.
  - **Render or raw data** (`.pdf`, `.csv`, generated `.html`) → it stays ignored, and it gets a row in the
    folder's `README.md`: file, size, date, what it is.
- Both indexes are required. `README.md` records what exists on disk but not in git. The Deliverables table
  records what was produced, for whom, and whether it was sent.

## Step 3 — the other files in the folder

Most projects hold files beyond the canonical ones, and a status in one of them goes out of date unseen. Run
this for every project, including one whose status file needed no edit — a clean status file is exactly the
case where the out-of-date status is elsewhere.

```bash
find <project> -name "*.md" -not -path "*/_archive/*" \
  ! -name SCOPE.md ! -name QUESTIONS.md ! -name context.md ! -name DECISIONS.md \
  -exec sh -c 'head -20 "$1" | grep -qE "(\*\*|#{2,4} )Status[:( ]" && echo "  $1"' _ {} \;
```

Do not simplify that command:

- `find`, not a `**/*.md` glob — globstar is off by default and a glob skips subdirectories.
- The `! -name` exclusions stop it reporting the status file against itself. Adjust them to the profile's
  status, questions and session-log file names.
- `**Status` unanchored — a status can sit mid-line after `**Owner:**`.
- `(\*\*|#{2,4} )` over 20 lines — some files declare status as a `## Status` heading below line 12.

Sort each hit:

| Bucket | Action |
|---|---|
| **Terminal** — a dated event | Nothing. "Built 2026-06-03" stays true. |
| **Ongoing** — a condition that will change | Date it and point: `**Status as of 2026-06-18:** 🟡 pre-build · current → SCOPE.md` |
| **External** — a human other than the user opens this file directly | Reconcile against the status file now. It may restate, so keep it true. |

- **Terminal vs ongoing is tense, not keywords.** Does the sentence describe an event that happened, or a
  condition that holds? "✅ both channels LIVE" has a ✅ but LIVE is a condition. "Deployed as a draft"
  contains BUILT but describes a present state.
- Recover the date with `git log -S '<the status string>' -- <file>`. If that fails, write
  `**Superseded — current → SCOPE.md**`.

## Step 4 — the questions file

Every 💬, 👁 and 💡 this session raised for the project goes in the profile's questions file. The profile's
"no project" questions file, if any, is for items with no project.

The file is one table:

```markdown
| id | Why care | Technical | Re-check | Type |
|---|---|---|---|---|
| C-ABC-NNN | Sales reps get new leads knowing nothing about them. … | `Normalize Lead` drops `inbox_url` (exec 1234). | Run exec on a new lead; is `inbox_url` on the contact? | 💬 |
```

(A workspace whose questions file uses another column set keeps it. Match the existing table.)

- **No questions file and a row to write?** Create the file: an H1 `# <Project> — open questions`, a
  one-line legend (`💬 decide` needs the user's call · `👁 verify` needs their eyes · `💡 suggest` is a finding
  nobody committed to), then the table.
- **`Why care` ≤ 40 words, cost to the user first** — in the profile's cost units
  (e.g. leads, hours, money or workspace quality).
  **`Technical` ≤ 25 words.** **`Re-check`** is one command or one read that shows whether the row is still
  true. Writing rules: the user's own writing rules, if the profile names them.
- **A 💡 needs a concrete artifact** (`file:line`, record ID, workflow ID, exec ID) **and a concrete
  consequence** in the user's terms. Missing either → it is not written.
- **Run the duplicate check (below) before every new row.** Allocate the id per **Ids** above.
- **Rows this session's work touched:** run their `Re-check`. Ruled by the user → Step 8 records the ruling.
  No longer true → Step 8 records it as resolved, with the evidence. Still true but changed → rewrite the row
  in place (replace, don't append).
- **A row leaves only through the rulings file.** Never delete one without recording it there.
- **A few files still carry `/unknowns` sections** (*Open now*, *Blocked*, *Fuzzy*, *Answered*) above or
  below the table. New rows go in the table. Leave the sections alone; `/unknowns` owns them.

## Step 5 — the session log

The profile's session log answers "why is it like this?" It is append-only. Use the profile's entry format.
Every format carries a `Verified` line.

- **The `Verified` line is the step-by-step record.** The chat report does not carry it. Example:
  `n8n <workflow-id> inactive, as SCOPE says · other files: 16 checked, all dated · questions: 0
  answered · lasting facts: nothing new · graph: 197 files · 276 links · 53 isolated · live sweep: 9 rows,
  1 stale`.
- **Never rewrite an old entry.** Append a correction and leave the original with a dated note.
- **An artifact gets its provenance here** — what question it answers, what it was built from, what was left
  out. Querying HubSpot directly is not the same as reading the dashboard, and nobody can reconstruct which
  it was later.
- No session log? Create it with the profile's new-file header, if it gives one.

## Step 6 — lasting facts, then the graph

Ask of each fact: would this still be true and useful on a different project?

- Yes → promote it to the profile's lasting-facts file or folder, by the routing that row gives.
- No → it belongs in the session log.
- **Nothing in a lasting-facts file may carry a build status.** A 🟢/🟡 there is a bug.
- **A new lasting-facts file gets its row in that folder's index (`README.md`) in the same pass.** An
  unindexed file is invisible.
- Gotchas go where the profile's Gotchas row says.

### Then regenerate the graph

Run the profile's graph command, after the writes. This is a script you supply (none ships with this skill)
that maps the links between the workspace's markdown files. It should print `N files · N links · N isolated ·
N rulings`; those numbers go in the `Verified` line.

- **Embed first, when the profile has an embed command.** It places projects by
  meaning and colours them by topic for the page. It loads its model only when a file changed (about 2 seconds
  otherwise). It prints `embedded N · reused N`, `topics: K · N files fit no topic well` and `orderings: X of Y
  hold`; all three go in `Verified`. `embeddings: skipped` or a missing install → the page keeps the last layout;
  say so in `Verified` and go on. `orderings` below Y/Y, or `ask the user about a new topic` → a 💬 in Step 8.
- **Then republish the page, when the profile names a graph artifact.** Read that artifact with the Artifact tool
  (`action: read`, its `url`), then publish the page the graph command wrote to the same `url`. The link stays the same;
  the page is new. No Artifact tool in this session → `artifact: not republished` in `Verified`.

- **Run it even when Step 6 writes nothing.** Steps 2–5 write markdown too.
- It may also rewrite a file index (the profile's Index row): one line per file (title, project, first
  sentence). Sessions search it first to find a file. It is never committed. The graph page goes outside
  the repo (e.g. `~/.claude/graph.html`), never inside a shared repo.
- A file that was never indexed shows as a new isolated node. A rising isolated count means the index rule
  was skipped.
- No graph command in the profile → write "graph: none" in `Verified`.

### Then link every unlinked file

Every file links to something. Run the graph command with `--orphans`; it lists every file with no link in or
out. A link is `[text](path.md)` or a backtick path to a real file; `[[name]]` does not count.

- **A file this session created or edited is on the list → link it before Step 9.** The checkpoint does not
  finish while it leaves one. Working, reference and meeting files get one top line, after any YAML front
  matter: `Project: [SCOPE](<relative path to the nearest SCOPE.md above>)`; no `SCOPE.md` above → `Index:
  [README](…)`, then `Rules: [CLAUDE](…)`. A meeting note keeps its text word for word below that line.
- **A deliverable or draft** (a file a client or another person receives, or one a `.docx`/`.pdf` is built
  from) gets no top line: the line would print in the document. Write its path into the artifact cell of its
  row in the status file's Deliverables table, as `(from <path>)`.
- **Other files on the list** (not touched this session) → link them too if the fix is one line; otherwise
  name them in `Verified`. Skip a file another session is editing (`git status` shows it modified and this
  session did not change it).
- Write the count in `Verified`: `orphans: N before · N after`.

## The duplicate check — run before writing ANY new row or entry

Steps 4, 7 and 8 create records. All three run this first. "Do not duplicate" with no method is not a check.

**1. Grep by artifact, not by wording.** Pull the identifiers out of what you are about to write. Grep the
project's questions, tasks and done-tasks files, then the no-project questions file and the rulings file.
Wording is a weak signal: five rows with almost no shared words have turned out to be one defect.

**2. Sort each identifier first. The two kinds behave differently.**

| Kind | Examples | A hit means |
|---|---|---|
| **Narrow** — names one thing | HubSpot record id `<record-id>` · n8n execution id `1234` · `compute-stats.js:9-10` · commit sha · campaign or lead id | a candidate duplicate. Stop and read it. |
| **Broad** — names a whole system | HubSpot property `hs_lead_status` · n8n workflow id · a field name | nothing on its own. Dozens of rows mention it. |

For a broad identifier, require a second identifier in the **same row**. A workflow id alone can return 26
rows; the same id plus a node or field name in one row returns 1.

**3. A candidate is not yet a duplicate.** Read it, then do exactly one of three things: **update it** ·
**cite it** (`extends T-ABC-NNN`) · or **state in the new record why it is separate**. Zero narrow hits is
the normal case for new work. It is a pass.

**4. Name what you grepped** in the `Verified` line. A check nobody can audit did not happen.

---

## Step 7 — the tasks file

Anything unfinished, blocked, or waiting on a person. **Per project, not global.**

Six columns: `id | Task | Done when | Needs | After | Pri`. A file still on five columns gains `After` the
first time this step edits it — every row, not just the new one. Never migrate files this step did not touch.

- **One row = one deliverable.** This is the rule that matters. A row holding two deliverables can never be
  closed. If what you are writing has two, write two rows and letter-suffix the id: `T-ABC-NNNa`,
  `T-ABC-NNNb`.
- **Every row carries a `Done when`** — one testable condition. Without it the row cannot be retired and
  will sit open forever. Good: "all 62 July exits carry a non-null `dropoff_reason`." Bad: "the data is fixed."
  If you cannot write a testable condition, you do not understand the task well enough to file it.
- **A `Done when` about a live system names the exact live object** — workflow id, property internal name,
  option value, campaign name, repo and test. "n8n `<workflow-id>` active" can be checked; "the form lane
  is on" cannot, and no other project's search will find it.
- **`Needs`** — `🤖` Claude alone · `🤝` Claude prepares, the user clicks · `🧑` only the user. Anything writing to a
  live system (HubSpot, n8n, Lemlist, Instantly, Clay, Slack) is 🤝 by default. Extra markers per the
  profile's formats.
- **`After`** — the row ids this one waits on, each with a two-word gloss (`T-ABC-NNN` (core)); `—` means it
  can start now. Ids only, no prose. A question id is allowed when the blocker is an unruled question.
- **`Pri`** — `🔴` blocking · `🟡` normal · `🟢` low. Three values only.
- **Ids:** per **Ids** above. Run the duplicate check first.
- **Closing a row is a move, not an edit.** Cut it out, append to the done-tasks file. Never leave a ✅ row.
  Then grep the closed id across that project's tasks file and clear it from every `After` cell; a cell
  left empty becomes `—`. An `After` cell naming a closed row is wrong.
- **A task is committed work with the answer known.** An undecided question goes to the questions file
  (Step 4). Filing one as a task makes it look actionable when it is not.
- **Execute the 🤖 rows you can finish this session** rather than filing them. They exist so they are not
  forgotten, not so the user reads them.
- **Build file tags.** For each build-steps file (the profile's build-steps row) this session created or
  edited, and that carries at least one `**Task:**` line:
  1. Every `### NN —` step has a `**Task:**` line. A missing one → add it, pointing at the build's
     summary row.
  2. Every id on a `Task:` line exists in that project's tasks or done-tasks file. A missing id →
     write the row (summary row if none exists) or fix the tag.
  3. Every box in the file is ticked → move the summary row to the done-tasks file and clear its id from
     every `After` cell.
  4. A step ticked this session whose `Task:` names its own row (🧑 or outside-the-build work) → check
     that row's `Done when` and close it if met.
  Result goes in `Verified`: "BUILD-form-financials.md: 9 steps tagged, 0 missing, summary row open."

---

## Step 8 — rulings

Runs once, after the project loop. Without it, items the user settled stay open and tomorrow's briefing is wrong.
Read the **active projects'** questions files and the no-project questions file. Never every project's file.

### First, ask what only the user can answer

Some things are in no system: whether a deck was sent, how it landed, whether a doc is still the one people
use. Ask **one batched question covering the whole session**.

```
Two things only you can settle:
  · july-funnel-by-source.html — sent to the growth team, or still a draft?
  · Growth-KRs.html — current KR set, or superseded by the July recap?
```

- **Never block.** Nobody may be watching. Ask once, then finish the run.
- **Answered** → edit that project's status file (the `Sent?` cell, or whatever it was about).
  **Unanswered** → a 👁 row in that project's questions file. Neither stays only in the chat.

### Then capture

Anything this session surfaced that the user has not settled and that is not committed work becomes a row, routed
per **Where things go**. Step 4's row rules apply.

- **Run the duplicate check before every row.** Grep the rulings file for a suggestion the user already rejected —
  it does not come back.
- Every row carries its type (💬 / 👁 / 💡). A no-project row also names the project it would belong to,
  or "workspace".

### Then look for duplicates already open

The duplicate check catches a **new** row repeating an old one. It does not catch **several old rows that are
one problem** — those share a root cause, not an identifier.

**Run this pass when a questions file this session touched holds more than 25 rows, at most once a week per
file.** Group its rows by subsystem, then ask one question per group: **does a single decision retire more
than one of these?**

- **Yes → fold them.** Keep the row with the strongest evidence. Add the other ids and the shared cause to
  its `Technical` cell. Record each other row in the rulings file as `FOLDED INTO <id>`, so its id still
  resolves.
- **No → leave them apart**, even when the cause is shared. A shared cause with three different fixes is three
  rows. Folding it hides three actions behind one vague row.

### Then sweep what this session's work already closed

For every task closed and every fix published this checkpoint, grep the project's questions file and the
no-project questions file for the artifact it touched and for any question id its notes cite. A task note
that says "this closes `C-ABC-NNN`" while `C-ABC-NNN` stays open is the case this catches. Close it here,
with the evidence.

### Then close

For each row the user ruled on, or that this session's evidence resolved:

- Write the ruling in the profile's rulings file, in the profile's ruling format. A row resolved by evidence,
  not by the user, says so and names the evidence.
- Remove the row from the questions file. Leaving through the rulings file is the only way out.
- Route the outcome: a 💬 also puts its rationale in the session log (Step 5) and its leftover work in that
  project's tasks file (Step 7); a 👁 stamps or corrects that project's status file (Step 2); an accepted 💡
  becomes a row in that project's tasks file.
- **Write the ruling even when the item becomes a task.** The decision and the work are separate records.
- Clear stale in-flight stamps. Any `🔨 in flight` older than a day with no agent behind it gets unstamped.
  Report it under "Needs you".

### Then route rulings about how Claude works

A ruling about how Claude writes or works with the user also goes into their rules, or the next session breaks
it again. A ruling about a project, a system or a record is not one: it stays in the rulings file only.

- **The rules folder** is the profile's Rules folder row: the `01-rules/` folder of the user's rules clone. No
  row → skip, and write `rules route: no rules folder` in `Verified`.
- **Pick one row** of the table below. No row fits → no edit; a 💬 row asks the user which section.
- **Edit one line.** A section with a blank slot (`___`) → fill the blank. Otherwise rewrite the bullet that
  covers the same point (rule 7, replace, don't append), or add one bullet in the section's own style. The line
  ends with its source: `(<who ruled>, <date>, <ruling id>)`. Never rewrite a whole section.
- **The rules guard asks the user before the edit** (`05-hooks/delete-guard.py`). Refused (an agent run) or the
  user says no → a 💬 row with the exact line, the file and the section. No other way in.
- The edit is in the rules clone, not this workspace. Step 9 names it under "Needs you": commit it there.
- `Verified`: `rules route: N routed · N to 💬`.

<!-- rules-routes -->
| Ruling about | File | Section |
|---|---|---|
| Pushback, agreement, banned phrases | `rules.md` | `1. Default skeptical` |
| Certainty tags | `rules.md` | `2. Tag every factual claim` |
| How technical things are explained to the user | `rules.md` | `3. Code vs business` |
| Plans before work | `rules.md` | `4. Plan first` |
| Wording, length or structure of chat answers | `rules.md` | `6. Write plainly` |
| Deletes | `rules.md` | `10. Never delete` |
| Tests | `rules.md` | `14. Test first` |
| How decisions are put to the user | `rules.md` | `15. Decisions the user must make` |
| Page changes and screenshots | `rules.md` | `16. Show page changes` |
| The user's edits to long drafts | `voice.md` | `2. Rules from your own edits` |
| Slack messages in the user's voice | `voice.md` | `3. Patterns from your own typing` |
| Public posts: openings, endings, layout, shortcuts | `voice.md` | `4. Public posts` |
| Something a generic draft does and the user never does | `voice.md` | `5. A generic AI draft does these` |
| Their role, title or scope | `persona.md` | `Role at work` |
| Tone toward the team; what they claim as theirs | `persona.md` | `How you write to your team` |
| How they want to work with Claude: reviews, plans, artifacts | `persona.md` | `How you like to work with Claude` |
<!-- /rules-routes -->

---

## Step 9 — show the diff, then ship

1. Run `git status` and `git diff`. Untracked masters from Step 2 appear here — stage them. An artifact
   registered in the status file that is neither tracked nor indexed is a bug.
2. **Check the three stops.** Run `python3 <this skill's folder>/tools/push-stops.py` from the repo root. It
   stops on a staged page file (before-and-after screenshots first) and on a staged file that also
   has unstaged edits (another session is editing it). Then read the staged diff yourself for the third stop:
   a name that could be a client's customer, tenant, applicant or worker (the profile's Privacy row). Staff
   the profile allows are fine.
3. **No stop → commit and push to the profile's branch without asking**, unless the profile's push rule says
   to wait. Conventional-commit subject describing the substance, not "checkpoint". Good:
   `docs(billing): receipts resume at step 3`. Bad: `docs: checkpoint`. Then show the user the report below, with
   the commit hash.
4. **A stop → do not commit.** Show the report, name each stop and the file, and ask the user for go. A page stop
   comes with the screenshots.
5. Push rejected because GitHub has newer commits → `git pull --rebase --autostash`, re-run step 2, push
   again. A rebase conflict is a stop.
6. **List the worktrees the user can remove.** Run `python3 <this skill's folder>/tools/worktree-list.py` from the
   repo root. It prints REMOVE or KEEP with a reason per extra worktree, then a command block. REMOVE lines
   and the block go under `Needs you` in the report; none → nothing there. Never run the commands: removal is the user's call.

Stage only what this session changed. Other work is often in flight in the same tree. A file holding another
session's edits too: stage only your hunks (`git diff <file>` → keep your hunks → `git apply --cached`).

## Report back

Two blocks. Plain sentences. **Every line under 72 characters** so it does not wrap in the terminal. Every
id gets a short gloss in brackets or words.

- **Saved** — lines added/removed per file this session changed: `git diff --numstat -- <files>`. New
  files: `wc -l`, marked `new`. Grouped by the profile's report levels, narrowest first. `Reached:` names
  the widest level, or `project only`.
- **Per project** — `Changed:` what is now true · `Logged:` the session-log decision · `Needs you:` what
  only the user can do, always present, `nothing` when nothing · `Checked live:` the Step 1 result ·
  `No change:` steps that wrote nothing, one line.

```
Saved — 4 files · +22 −18 lines

  Project   projects/reply-agent/
              SCOPE.md        +4 −2
              TASKS.md        +1 −1
  Root      DECISIONS.md      +15 −14
  Facts     notes/reference/
              tool-setup.md   +2 −1

  Reached: root + notes/ — this session changed shared rules,
           not just the project.

reply-agent
  Changed:   reply agent steps 01–03 done. Next: 04, signed
             email clicks.
  Logged:    email auto-send is blocked in code, not by the
             shared switch.
  Needs you: nothing.
  Checked live: new reply agent is off, as the doc says.
                The 2 old reply agents are still on.
  No change: 16 other files · questions · lasting facts
```

## Before you report back, confirm

The steps most often skipped:

- The profile was read first, and every file written is the one the profile names.
- The Step 3 grep ran for **every** project touched, not only the ones whose status file changed.
- The graph command re-ran.
- Every 💬, 👁 and 💡 went to the project's questions file unless it has no project.
- Every id came from max across **all** of its files, re-grepped right before the write.
- The duplicate check and the closing sweep ran, and `Verified` names what was grepped.
- Nothing the user answered sits only in the chat.
