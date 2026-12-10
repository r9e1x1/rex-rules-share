---
name: n8n-tests
description: Prove an n8n workflow makes the decisions the user would make — before a new workflow is built and after every change to an existing one. Builds the expected-results table, the replay check that compares the live Code nodes against it, and test runs for paths no past run reached. Use when a build step tests an n8n workflow, when the user says "test this workflow", "replay check", "expected results", "regression test", or before publishing a change to a workflow that touches leads, replies or bookings. Works in every workspace.
---

# n8n tests

A workflow is proven when its decisions match the user's answers on a fixed set of cases, and a check shows it can
fail (the decree on right answers before the build). The method comes from two builds: the BDA referral form build (its expected-results file
was locked before the build) and the machina loop's reply-agent check (`BUILD.md` steps 12, 15 and 16).

Three parts, in this order: the **expected results** (the right answers), the **replay check** (a script that
compares the workflow's decisions with them), and **test runs** for paths no past run reached.

## When

| Situation | What to build |
|---|---|
| New workflow | Expected results first, from the spec's hard cases (`/to-spec`). No past runs exist, so every row is a ZZTEST input run with `test_workflow`. The replay check comes once the Code nodes exist. |
| Change to an existing workflow | The table from 15–25 past runs, corrected by the user, before the change. The replay check runs before and after it. |
| Settings, credentials or a copy change with no decision in it | Nothing here. Say so in the build file. |

A decision is anything a node decides: route, owner, label, send or hold, the next state.

## 1. The expected-results table

**From past runs (a workflow already live).**

1. Read 30–80 recent executions with `search_workflow_executions` and `get_workflow_execution`. Pick 15–25
   that cover as many decision paths as possible.
2. One row per run: execution id · a 60-character excerpt with names masked · the key decisions on one line ·
   **should happen**, pre-filled with what happened.
3. Below the table: each decision path no row reached, with a ZZTEST input for it (section 3).
4. The user corrects the "should happen" column. That is a 🤝 step: Claude turns the table into an artifact page
   (the Artifact tool), the user comments on the wrong rows, Claude writes their answers in. Never fill an answer the user has not given.

**From the spec (a new workflow).** One row per hard case and per decision path in the spec: the input,
then what should happen. The answers are the user's, never worked out from how the workflow is built.

**Then lock it.** Record the fingerprint in the build file header (`/to-tickets`):
`shasum -a 256 <file>`. No step edits the file.

**Privacy.** The table holds no emails, URLs, phone numbers or unmasked names. Check before every commit:
`grep -E "@|https?:|www\.|[0-9]{7,}" <table>`. Each hit is a stand-in or an id, or it is removed. Raw
execution data goes in one scratch folder outside git; `Verified:` names the `rm -r` command for the user
(rule 10).

## 2. The replay check

A folder next to the build file, plain Node with no packages:

| File | Holds |
|---|---|
| `check.js` | The check. Exit 0 pass · 1 fail · 2 no live workflow to compare. |
| `fixture.json` | One entry per table row: the saved inputs to the Code nodes, and the user's answer. Names, emails, links and free text swapped for stand-ins. |
| `build-fixture.js` | Rebuilds `fixture.json` and `code/` from the table. Replays each row raw and scrubbed; both must give the same decisions. |
| `code/` | A copy of each Code node, one file each. |

What `check.js` does, in order:

1. **Live copy.** Reads the live workflow from a file pulled with `get_workflow_details`. Plain Node cannot
   reach the n8n connector, so the session pulls it first, or `N8N_API_URL` and `N8N_API_KEY` are set.
   Fails if any file in `code/` differs from the live node: `FAIL node "<name>": local copy differs from live`.
2. **Replay.** Runs each row's saved inputs through the Code nodes in workflow order. Fails on the first
   decision that differs from the user's answer, naming the row, the execution id, and both values.
3. **Known bugs.** A row the user marked wrong in the live workflow, with an open fix task, prints
   `KNOWN BUG … fix task T-…` and does not fail. Remove the exception once the fix is published.

**Every node that writes or reads the field under test is in the test.** A change to a field passed between
nodes (a button's value, a card's context, an envelope) is tested on every node that sets it and every node
that reads it, not only the nodes the change edited. Find them by searching all node code in the live version
for the field name (`get_workflow_version`, then `jq`). Each one gets a `code/` copy and a row whose answer
needs the field. A node with no local copy is a gap to close now, never a click test for later. Cost seen:
a reply-agent fix (2026-11-19) tested `Build Card` and `Parse Interaction` for the closer id `cl`;
`Build Edit/Skip Card` also rebuilds that value, had no copy, and dropped `cl`, so Send after Edit saved no
closer (a second fix task).

**AI output is not tested.** The replay uses each run's saved model answer and tests the Code nodes around
it (the user, 2026-10-22). Whether the model's answer is right is a separate eval, with its own sample and pass
mark.

**Show it can fail.** Before ticking the step, record both in `Verified:`:
- one `expected` value flipped in a copy of the fixture → `FAIL row N`, exit 1
- one comment added to a copy of a `code/` file → `FAIL node …`, exit 1

A check that has never failed proves nothing.

**The build file's `Check:` line:**
`echo "<fingerprint>  <table>" | shasum -a 256 -c - && node <folder>/check.js --live <pulled workflow file>`

## 3. Test runs for paths no past run reached

1. `prepare_workflow_pin_data` on the workflow returns the shape each pinned node needs. Fill it with the
   row's ZZTEST input. Use fake names only.
2. `test_workflow` with that pin data. It replaces the trigger, every node with credentials and every HTTP
   node with the pinned data, so HubSpot, email and Slack nodes do not really run. Code, If and Set nodes run
   for real. Nodes without credentials that read or write files also run for real: check for them first.
3. Record the execution id in `Verified:` and compare its decisions with the row's answer.
4. A test that must write to HubSpot uses a `ZZTEST —` contact. The cleanup is one 🧑 row with the exact
   delete command (rule 10).

## 4. Before publishing

1. Run the replay check on the draft. It must pass.
2. Read the change: `get_workflow_history` for the version ids, then `get_workflow_versions_diff` from live to
   draft. A fresh session reads that diff for bugs, not the session that built the change: missing error
   paths, a field read from the wrong place, a branch that drops items, a send with no approval gate.
   `/review-prs` item 5 does this for loop pull requests.
3. Publishing is 🤝: the user's go-ahead, then `publish_workflow`.

## Don't

- Don't work an expected value out from the workflow's own logic. The test would only repeat the code.
- Don't call a live model in the replay check.
- Don't publish a workflow to test it. Test runs use pinned data.
- Don't edit the locked table during the build. A wrong answer is the user's call; they approve a new version.
- Don't delete test data, scratch folders or ZZTEST records. Hand the user the command.
