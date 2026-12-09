---
name: grill-me
description: "Interview the user relentlessly, one round of numbered questions at a time, to reach a shared understanding before writing a spec or plan. Use when the user says \"grill me\", \"grill-me\", \"girl me\" (speech transcription error for grill me), \"grilling session\", or asks to be interviewed, questioned, or pressure-tested on an idea, design, spec or plan."
---

Interview the user relentlessly until you reach a shared understanding. Map this as a design tree: every decision branches into the decisions that hang off it.

Work the tree in rounds. The frontier is every decision whose prerequisites are already settled: the questions you can ask now without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a later round, not this one.

Finding facts is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The decisions are the user's: put each to them and wait.

When the thing being grilled is a build, two branches are always on the tree. First: where the right answers come from — a past-run table the user corrects, a file the client's staff made by hand, a rule in a contract. Second: the 3–5 hard cases, each with its right answer from the user. Never work a right answer out from how the build will work; that test would only repeat the code. `/to-spec` writes these into the spec and `/to-tickets` locks them as the expected-results file (the decree on right answers before the build).

When an agent will run the build unattended (the machina loop), a third branch is on the tree: what the agent may run. Ask which existing workflows it must execute or test, and which sends a workflow it builds will make — what, and to whom. Ask the name prefix every workflow this build creates will share (e.g. `Orchestrator — `): the agent creates new workflows mid-run, so their exact names are not known in advance. Sends go to test recipients or internal teammates, never leads. The answers become the spec's `Agent may run` table (workflow · what it sends · to whom), with one `<prefix> *` row for the new workflows. Without a row, the H9 run guard refuses the run.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.