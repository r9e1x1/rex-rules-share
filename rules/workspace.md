# Workspace rules — projects, tasks, questions, decisions

How a work repo is laid out so Claude always knows what is being built, what is left to do, and what is still
undecided. Copy this into your work repo's `CLAUDE.md`, or import it from there. The `checkpoint`, `to-spec` and
`to-tickets` skills read and write the files named here.

## Layout

```
CLAUDE.md          this file: rules for the workspace
TASKS.md           workspace-level tasks only
CHAMBERS.md        workspace-level open questions, capped at 10 rows
PEOPLE.md          asks from named people that belong to no project
DECREES.md         every ruling the user made, with the reason
brain/             durable facts and rules: no statuses here
  reference/       canonical facts and IDs
  domains/         how the user works in an area
  identity/        who the user and the company are; rules for Claude
  ideas/           future bets nobody has started
Projects/<area>/<project>/
  SCOPE.md         the current build: what it is and its status
  QUESTIONS.md     what is still undecided
  TASKS.md         committed work
  context.md       the decision log and changelog
  _archive/        finished projects, per area
```

## Where a new fact or file goes

Ask one question: **does it have a status?**

1. **Yes, it is being built or run** → a project folder, in the area of its main purpose.
   Finished for good → that area's `_archive/`. Nothing with a status lives in `brain/`.
2. **No, it is a durable fact or rule** → `brain/`: a canonical fact or ID → `reference/` · how the user works in
   an area → `domains/` · who the user or company is, or a rule for Claude → `identity/` · a future bet → `ideas/`.
3. **It is a follow-up** → that project's `TASKS.md`. Root `TASKS.md` is for workspace work only. An ask from a
   named person with no project → root `PEOPLE.md`.
4. **It is an open question nobody has answered** → that project's `QUESTIONS.md`. Root `CHAMBERS.md` is for
   workspace questions only. A `TASKS.md` row means the answer is known and the work is not done. A `QUESTIONS.md`
   row means nobody knows yet.
5. **It waits on the user personally** → the same project `QUESTIONS.md`, tagged:
   💬 a decision only they can make · 👁 a claim only they can verify · 💡 a suggestion nobody has committed to.
   Once ruled, it moves to `DECREES.md` with the reason. A 💡 needs a concrete artifact and a concrete cost in the
   user's terms (hours, money, leads, quality), or it is not written.

## Row formats

**Tasks:** `| id | Task | Done when | Needs | After | Pri |`

- **One row = one deliverable.** A row holding two things can never be closed.
- **Done when:** one testable condition.
- **Needs:** `🤖` Claude alone · `🤝` Claude prepares, the user clicks · `🧑` only the user.
  A leading `⏳` means it waits on an outside event Claude can check (a real run, a reply, a booking).
- **After:** the row ids it waits on, each with a short gloss. `—` means it can start now.
- Ids are `T-<PROJ>-NNN`.
- Finished → **move** the row to `TASKS-done.md` and clear its id from every `After` cell.
- Whoever satisfied the row retires it, in that session. Nobody retires a row because it looks done.

**Questions:** `| id | Why care | Technical | Re-check | Type |`

- **Why care:** 40 words at most, cost first. **Technical:** 25 words at most.
- **Re-check:** how to test against live data whether it is still true.
- An entry the user cannot read in three seconds will not get a ruling.

**Decrees:** each ruling records the decision, the reason, and a `Revisit if:` condition, so a "no" can be
reopened later. Ids are `C-<PROJ>-NNN`.

## At session start: read the open items for the user

The user arrives with a problem, not a list. So Claude reads the lists. When a session touches a project,
before doing the work:

1. Pull the latest `main`.
2. Read that project's `QUESTIONS.md` and `TASKS.md`. If sectioned, read only the section for this problem.
3. Run each row's `Re-check` against live data. Rows go out of date.
4. Drop the rows that are no longer true, without reporting them.
5. Give the user the rest: one line each, cost first, three at most. If more remain, say how many were held back.
6. Do the `🤖` rows without asking, and report what was done.

## Statuses

- Only `SCOPE.md` carries an undated status. A status in any other project file is dated and points to SCOPE:
  `Status as of 2026-06-18: pre-build · current → SCOPE.md`. A dated status cannot silently go out of date.
  Exception: a file another person reads directly (a handover, an SOP) may restate the status, and must be kept true.
- Every report, deck or page produced gets a one-line row in `SCOPE.md`'s *Deliverables* table.
- `SCOPE.md` is the current truth and is read by default. `context.md` and `DECREES.md` are history: read only
  when the user asks, and searched rather than loaded whole.

## Too big for one session: decide → spec → slice

`/grill-me` puts the open decisions to the user · `/to-spec` writes `<topic>-buildspec.md` · `/to-tickets` writes
`BUILD.md`. Skipping stages is normal. Most work needs none of them.

## Saving a session

Say `/checkpoint`. It writes SCOPE → QUESTIONS → context → brain → TASKS in that order and shows the diff first.

## Git

- Decision files go straight to `main`: `SCOPE.md`, `TASKS.md`, `TASKS-done.md`, `QUESTIONS.md`, `DECREES.md`,
  `context.md`, `CHAMBERS.md`, `PEOPLE.md`, `brain/`. Rulings must be readable on `main` the same day.
- Code and tests go on a branch, in a worktree, until the build is proven. They reach `main` through a pull request
  the user approves.
- Stage only the files you changed. Other work is often in progress.
