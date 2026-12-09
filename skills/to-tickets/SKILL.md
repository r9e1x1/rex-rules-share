---
name: to-tickets
description: Slice a build spec into ordered, checkable build steps in a BUILD-<short-desc>.md in the project folder, each declaring what blocks it. Use when the user says "break this down", "slice this", "turn the spec into steps", "/to-tickets" — and only when the build spans more than one system or more than one session. Works in every workspace; the workspace's CLAUDE.md says where files go. Forked from mattpocock/skills — writes to the project folder, not .scratch/ or an issue tracker.
disable-model-invocation: true
---

# To Tickets

Break a build spec into **steps**. Each step is a narrow but complete path that can be built and verified on
its own, and each names what must be done before it can start.

## When NOT to use this

**Only slice a build that spans more than one system or more than one session.** A 12-node n8n workflow
does not need a build file; it needs a build session. If you can't name the second system or the second
session, say so and skip it — the spec is enough.

> Forked from `mattpocock/skills` on 2026-07-30; made workspace-neutral and moved to `~/.claude/skills/` on
> 2026-10-16. The upstream version writes one file per ticket into `.scratch/` or an issue tracker. Neither
> exists here. This copy is the live one. Do not re-sync it from upstream.

## Where it goes

One file per build, `BUILD-<short-desc>.md`, next to the project's `SCOPE.md` and `TASKS.md`. `<short-desc>` is
two to four lowercase words joined by hyphens, naming the change: `BUILD-form-financials.md`. A project is built more
than once: the first build, then each change after it. Each build gets its own file. A finished build file stays
where it is, so no file is moved or overwritten. Older files named plain `BUILD.md` keep their name. Read the
workspace's `CLAUDE.md` first for the id format and the task-row format.

| Workspace | Build file | Spec it reads | Vocabulary and gotchas |
|---|---|---|---|
| Work repo (`~/Documents/<work-repo>`) | `Projects/<bucket>/<name>/BUILD-<short-desc>.md` | `<topic>-buildspec.md` | `_brain/reference/glossary.md`, the `_brain/domains/` file (`automation.md` before an n8n build) |
| Consulting client | `1-projects/<n>-<project>/BUILD-<short-desc>.md` | `2-working/build-spec.md` | `COMPANY.md`, `playbook/lessons.md` |

One file per build, not one per step: every extra filename is a filing decision with no right answer, and one file lets the user
see the whole build and tick boxes as it lands.

## Process

### 1. Read the spec

Work from the spec if it exists, otherwise from what the user passed or the conversation. Its **Build order** is
the first draft of the steps. Use the workspace's vocabulary in step titles.

**Lock the expected results (the decree on right answers before the build).** Before step 01, write the spec's hard cases and their answers as
the **expected-results file**: one row per case, the input and what should happen. It sits next to the build
file as `expected-<short-desc>.<json|csv|md>`. A code build keeps its answers in its repo's test files instead,
and the build file names each one. The user approves the file with the breakdown (step 3). Then record its
fingerprint: `shasum -a 256 <file>` prints a code that changes if one character of the file changes. No step
edits the file. A wrong answer in it is the user's call: they approve a new version, and the build file's
fingerprint is replaced. A build whose spec has no hard cases (a layout or settings change) gets no file; the
build header says so.

### 2. Slice it

<slicing-rules>

- Each step cuts a **narrow but complete path** — input through to the result — not a horizontal layer.
  "Read one DTR page and write one workbook row" is a step; "build all the readers" is not.
- **Step 01 is the tracer bullet:** the thinnest real path end to end, kept and extended, not thrown away.
- Each step is **verifiable on its own**: a test file with known answers, an execution ID, a row count, a
  side-by-side check.
- Each step fits in one session.
- **Nothing that sends is a step on its own.** Sending is gated behind the user's approval, so the step ends at
  the draft or the approval card.
- The live system keeps working between steps. If staff or leads are stuck halfway through, the slice is wrong.
- **A dry run over real records comes before any step that publishes.** Test records prove the cases you thought
  of; real records show the ones you did not. The dry run reads the real input the live path will see (the real
  repliers, the real batch), writes nothing, and reports what each record would get: which match, what it creates,
  what it overwrites. The publishing step is blocked by it, and the user reads the counts first. It cost a duplicate
  company on most replies once: the dataflow build matched companies on test contacts that had none, and real
  repliers mostly already had one (2026-11-01).
- A step blocked by a person (access, a signature, an answer) says who, and the task row that tracks it.

</slicing-rules>

**The exception: wide changes.** When one mechanical change spreads across many records, files or workflows
— renaming a field everything reads, changing a workbook layout every client uses — no narrow slice can land
cleanly. Sequence it **expand → migrate → contract**:

1. **Expand** — add the new form *beside* the old. Nothing breaks; both exist.
2. **Migrate** — move readers and writers over in batches, each batch its own step.
3. **Contract** — remove the old form once nothing reads it, blocked by every migrate step. Removal is a
   delete: it is a 🧑 task for the user, not a step Claude runs.

### 3. Check the breakdown with the user

Show the numbered list — title, blocked-by, what it delivers — and ask:

- Is the size of each step right?
- Are the blocking edges real, or just an assumed order?
- Anything to merge or split?
- Is every answer in the expected-results file right?

Change it until they approve. Then write the file.

### 4. Write `BUILD-<short-desc>.md`

```markdown
# <Project> — Build

**Spec:** <link to the spec>
**Expected results:** <link to the file>, approved by the user <date>. sha256 `<fingerprint>`. No step edits it.
**Verification:** <the one from the spec — how each step gets proven>

## Steps

### 01 — <title>
**Blocked by:** none — start here
**Needs:** 🤖
**Task:** T-<PROJ>-NNN (<plain-language gloss>)
**Delivers:** <the end-to-end behaviour this makes work>
**Check:** <optional — one shell command that exits 0 when the step works>
- [ ] <acceptance criterion>
- [ ] Verified: <test file / execution ID / count — filled in when done>

### 02 — <title>
**Blocked by:** 01
...
```

Numbered from `01` in dependency order, blockers first. Work any step whose blockers are all ticked.
No file paths or code snippets in step bodies; they go stale. A schema or field map is the exception, and
so is the `Check:` line.

- **`Needs:` goes on every step.** `🤖` Claude alone · `🤝` Claude prepares, the user clicks · `🧑` only the user. The
  `/machina` loop runs `🤖` steps only. It stops at `🤝`, `🧑` or a missing line, so a step with no
  `Needs:` never runs unattended. When unsure, write `🤝`. Writes to an unpublished n8n workflow, a test table,
  or a HubSpot contact (test or real) count as `🤖`; publishing, Lemlist and Instantly leads and live settings
  are `🤝`.
- **A `🤖` step never asks the agent to wait.** A delay the build needs is a Wait node inside the n8n workflow.
  The agent starts the workflow, then re-reads the execution until it finishes. A pause by the agent itself is
  refused by the auto-mode check and stops the run.
- **A `🤖` step has no box that waits on the GitHub check.** The loop pushes its branch only after it stops, so
  GitHub has no result while the step runs, the box stays unticked and the step fails twice (a client build, 2026-11-06, $5.50).
  Put that box on the merge: the user merges, the check runs, and the box is ticked on main.
- **A `🤖` step may insert and update rows in the pool, never delete them.** Test rows it creates are listed as
  one `🧑` cleanup row with the exact delete command, for the user to run when the build ends.
- **`Check:` is optional.** One shell command, run from the repo root, that exits 0 when the step works. The
  loop runs it after the session and fails the step on any other exit code. Leave it out when the proof is
  an execution ID or a side-by-side check a person reads.
- **A step tested against the expected results starts its `Check:` with the fingerprint check:**
  `echo "<fingerprint>  <file>" | shasum -a 256 -c - && <the step's own check>`. If the file was edited, the
  step fails.

### 5. Tag the steps to `TASKS.md`

The checkboxes in the build file are each step's status. Do not copy them into `TASKS.md`: two files holding the
same status drift apart and nothing checks them.

- **One summary row per build** in the project's `TASKS.md`: Task = "Work the steps in `BUILD-<short-desc>.md`", Done
  when = every step is ticked. Reuse the row if one already covers this build.
- **A step gets its own row only when** it needs the user alone (🧑), or it creates work outside the build — a
  delete, a permission or access change, a cleanup. That row's `After` names the step with a gloss:
  `BUILD step 04 (payroll compare)`.
- Rows follow the workspace `CLAUDE.md` task format.
- **Retiring:** the session that ticks the last step moves the summary row to `TASKS-done.md` and clears its
  id from every `After` cell.

### 6. Update `SCOPE.md`

Point it at the build file and set the status to building once step 01 starts. `SCOPE.md` stays the answer to
"where does this stand"; the build file is the detail underneath it.

## Don't

- Don't slice a single-session build.
- Don't write a new build into an existing build file. A new change gets a new `BUILD-<short-desc>.md`.
- Don't write one file per step, or one `TASKS.md` row per step.
- Don't slice horizontally — "all the readers", "all the columns", "then wire it up" is not a step.
- Don't make a step that sends to real people without an approval gate in front of it.
- Don't invent blocking edges. If two steps can be done in either order, say so.
- Don't let a step edit the expected-results file, and don't fill in an answer the user has not given.
