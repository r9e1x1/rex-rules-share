---
name: to-spec
description: Turn what has been decided about a build into a build spec in the project folder — the problem, the design, the build order (roadmap), how each piece is proven, the cost, and the choices still open for the user to grill. Use when the user says "write the spec", "spec this out", "/to-spec", or after a project's QUESTIONS.md has emptied. Works in every workspace; the workspace's CLAUDE.md says where files go. Forked from mattpocock/skills — no issue tracker, cost is mandatory.
disable-model-invocation: true
---

# To Spec

Takes what is already decided — in this conversation, in the project's `QUESTIONS.md`, in its decision log —
and writes it up as a **build spec** in the project folder. The spec is written for the user to read and grill.

**Do not interview the user while writing.** When a choice is not decided, make the best default, mark it in
**Open for grilling**, and keep writing. The user grills the spec after it exists. A question only staff or a client
can answer goes in the project's `QUESTIONS.md`, not into the spec as a fact.

> Forked from `mattpocock/skills` on 2026-07-30; made workspace-neutral and moved to `~/.claude/skills/` on
> 2026-10-16. This copy is the live one. Do not re-sync it from upstream.

## Where it goes

Read the workspace's `CLAUDE.md` first. It sets the folder layout, the id formats and the decision log.

| Workspace | Spec file | Decision log | Shared vocabulary and gotchas |
|---|---|---|---|
| Work repo (`~/Documents/<work-repo>`) | `Projects/<bucket>/<name>/<topic>-buildspec.md` | `context.md`, `DECREES.md` | `_brain/reference/glossary.md`, the `_brain/domains/` file for the system (`automation.md` for n8n, `hubspot-management.md` for HubSpot) |
| Consulting client (`~/Documents/consulting/<client>`) | `1-projects/<n>-<project>/2-working/build-spec.md` | that project's `DECISIONS.md` | `COMPANY.md`, the project's `3-reference/process-map.md`, `playbook/lessons.md` |
| Anywhere else | next to the project's `SCOPE.md` | whatever the workspace uses | ask the user once where it goes |

Existing spec files keep their names. Then update `SCOPE.md` to point at the spec and register it where the
workspace registers documents (consulting: the Deliverables table).

## Process

### 1. Gather what is decided

- `SCOPE.md`, `QUESTIONS.md` (answered rows and **Out of scope**), the decision log. The decision log holds the
  *why* behind each choice; the spec keeps it.
- Any design already written for the client (a proposal section, a build design). **Link it; do not copy it.**
  The spec says how *we* build; the client document says what *they* get. Two copies of the same table drift.
- Any book or reference the user names. Cite chapter or topic, and say how it changes the design — not a summary.
- **Read the real inputs when they exist** (sample files, exports, schemas). A rule taken from a real file
  beats a rule recalled from a meeting. Where a rule is guessed, say so.

### 2. Settle verification before writing

**How is each piece proven to work before it touches a real customer, worker, lead or borrower?** It shapes
the build order.

| System | How you prove it |
|---|---|
| Code (C#, Python, JS) | Tests on fake data with known answers; then a run on real files compared with what staff produced by hand |
| AI reading documents | A labelled sample: the number of fields read right out of the number checked, per document type |
| Excel output | The filled workbook opened next to the hand-filled one; every formula cell unchanged |
| n8n | Pinned test data on the trigger + a `test_workflow` run; record the execution ID |
| HubSpot | A `ZZTEST —` record, run against it, verify, then hand the user the delete |
| Outbound | A dry run on ~5 rows; bounce rate under 3–5% |
| Anything that sends | Draft first, approval checkpoint; nothing sends without the user's go-ahead |

Pick the approach and write it in. If it is a real choice, put it in **Open for grilling**.

**The expected results (the decree on right answers before the build).** For a build that will get a build file, write two things into
Verification: where the right answers come from (a past-run table the user corrects, a staff-made file, a contract
rule), and the 3–5 hard cases with the user's answer for each. The answers come from the user, the client's staff or
their files — never from how the build works, or the test only repeats the code. A hard case with no answer
yet goes in `QUESTIONS.md`. `/to-tickets` turns this into the locked expected-results file.

**Agent may run.** For a build an agent will run unattended, write the grill's answers as an `Agent may run`
table in Design: workflow · what it sends · to whom. Sends go to test recipients or internal teammates, never
leads. Write "none" when the build runs nothing existing and sends nothing. An existing workflow's row names
its 16-character n8n id. The workflows the build creates get one row named `<prefix> *` (e.g. `Orchestrator — *`):
the H9 run guard matches it against every workflow the agent created whose name starts with the prefix; any
other name must match n8n exactly. The loop copies this table for the guard before each run; without a row the
guard refuses the run.

### 3. Write the spec, then update SCOPE.md

<spec-template>

# <Project> — build spec

**Status · date · for whom · sources** (one line each). Link the client-facing design and the decision log.

## Problem

From the point of view of whoever feels it — the client's staff, the user, a lead. With the number it costs.

## Solution

What gets built, from that same point of view. No implementation detail.

## Scenarios

A numbered list: every actor, and **every failure path**.

1. As a <actor>, I want <capability>, so that <benefit>

Happy path first, then: bad or missing input, the same input arriving twice, a re-run, an outside service
down, nobody acting on a flag. Silent failure is the default bug in every automation; spec the loud version.
Keep it proportional: a few actors and their failure paths, not forty rows.

## Design

- Which systems are touched, and which one holds the official copy of each piece of data. Everything else
  is a copy made from it and can be made again.
- The data contract — fields, ids, where each value comes from. A table or a state list is fine here.
- The rules the program applies (business rules), each with its source and a [Certain]/[Likely]/[Guessing]
  tag. Unconfirmed rules point to their `QUESTIONS.md` row.
- Trigger and cadence. What happens on a re-run.
- What is deliberately left to a person, and why.
- Anything a future session would otherwise work out again.

No file paths or code snippets in prose; they go stale. A schema or rule table that encodes a decision
exactly is the exception.

## Build order

The roadmap. **Step 1 is a tracer bullet:** the smallest real path from the first input to the final output,
built with real code that stays. Every later step adds to that working path. Each step: what it adds, how it
is proven (from Verification), what blocks it (a person, data, access). Mark which steps can start now.

## Verification

From step 2. Specific: the test files, the sample size, the pass mark. For a build that gets a build file:
where the right answers come from, and the 3–5 hard cases with their answers.

## Cost

| Line | Today | After |
|---|---|---|

Mandatory when the build adds, removes or changes a paid tool or a running cost. Per month, and per unit
(per page, per lead, per cut-off) where volume makes it meaningful. Include the user's build hours if the price
is fixed.

## Out of scope

What this deliberately does not do. Carry **Out of scope** across from `QUESTIONS.md` if it exists.

## Open risks

What could still go wrong, and what reduces it. Anything unverifiable goes here, marked as such.

## Open for grilling

The defaults Claude chose that the user has not ruled on. One row each: the choice, the default, the strongest
reason against it. The user grills these; each answer becomes a ruling in the decision log and the row is removed.

</spec-template>

### 3b. Fresh review

You wrote the spec knowing everything said in this session, so you cannot see what it leaves out. Two
reviewers who know nothing else can. Before the user sees the spec:

1. **Start two fresh subagents in one message,** so they run in parallel. Fresh means a new agent
   (`general-purpose`), never a `fork`: a fork copies this conversation and agrees with the spec. Give each
   only the spec's file path and its brief below. No summary, no decision log, no hint of what you expect.
2. **Reviewer A, the builder.** Brief: "You are about to build step 1 of this spec and can ask nobody. Read
   only this file. List each fact you would need and cannot find in it: a field, an id, a source, a rule, a
   pass mark. At most 10 findings. Each quotes the line or names the section it is about."
3. **Reviewer B, the skeptic.** Brief: "Read only this file. Find where it is wrong or will fail: a failure
   path no scenario covers, a test that would pass while the build is wrong, a cost line missing, two
   sections that contradict each other, a rule tagged Certain with no source. At most 10 findings. Each
   quotes the line or names the section it is about."
4. **Sort every finding yourself.** Check it against the decision log and `QUESTIONS.md` first.
   - Already ruled → drop it. The spec may need the ruling's reason added; add it.
   - A plain error (wrong fact, missing section the template requires) → fix the spec.
   - Anything else → a row in **Open for grilling**, marked `(fresh review)`.
5. Do not show the user the raw reviewer output. They see the spec after the sort.

### 4. Report

Say where the spec was written, what `SCOPE.md` now says, how many rows are in **Open for grilling**, and
whether `/to-tickets` is warranted — only if the build spans **more than one system** or **more than one
session**. Give the fresh review's counts: findings, dropped as already ruled, fixed, added for grilling.

## Don't

- Don't interview while writing. Defaults go in **Open for grilling**; staff questions go in `QUESTIONS.md`.
- Don't copy the client's design document into the spec. Link it.
- Don't write a spec for work that fits in one session; `SCOPE.md` already covers it.
- Don't skip Cost because the change "looks free". Plan tiers and per-use prices are where cost hides.
- Don't invent a rationale. If you don't know why something was decided, read the decision log or mark it.
- Don't put personal data from real input files into the spec. Describe rules and layouts, not people.
