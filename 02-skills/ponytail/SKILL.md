---
name: ponytail
description: "Run Ponytail's 6-step order on a decision, a request or a build idea: does it need to exist, do we already have it, does the platform do it, does a tool we pay for do it, can it be one small change, and only then build the smallest thing. Stops at the first step that answers it. Use when the user asks for something new (a workflow, skill, script, HubSpot property or automation), or before a plan for a change to a build. Skip one-step edits and non-build work (decks, drafts, replies). Also when the user says \"/ponytail\", \"ponytail this\", \"run the 6 steps\", \"pony tail\" (speech-to-text spelling)."
---

# Ponytail — 6 steps before building anything

Taken from Ponytail (github.com/DietrichGebert/ponytail, MIT).
The user, 2026-10-26: a skill they invoke to make a decision or diagnose a request. The plugin is not installed.

The input is a request (a Slack spec, a task row, an idea) or a decision. Walk the steps **in order** and
**stop at the first one that answers it**. The answer is the smallest thing that meets the need.

## The steps

1. **Does it need to exist at all?** Name what it costs the user if nobody builds it: leads, replies, meetings,
   hours, money or workspace quality. No cost you can name → the verdict is "don't build".
2. **Do we already have it?** Search before answering: the workspace (`grep` the project folders, `SCOPE.md`,
   `TASKS.md`, `DECREES.md`), n8n (`search_workflows`), existing skills. A workflow that already receives the
   same input counts, even if it does something else with it today.
3. **Does the platform do it natively?** HubSpot form settings and workflows, n8n built-in nodes, Google
   Workspace features, Slack workflows. A setting beats a workflow.
4. **Does a tool we already pay for do it?** HubSpot, Lemlist, Instantly, Clay, n8n, Google Workspace.
5. **Can it be one small change?** One node, one property, one setting, one line in an existing Code node.
6. **Otherwise, build the least that works.** Say what is left out and when to add it.

## Rules

- Each step's answer is a fact you checked this session, tagged [Certain] / [Likely] / [Guessing]. A
  [Guessing] answer names the check that would make it [Certain]. Never skip a step because it "obviously" fails.
- Never cut validation, data-loss handling or security to make a step pass. Draft-first and the user's approval
  gates stay.
- Point out what in the request is already done somewhere else. Overlap is the most common finding.
- Do not build. The output is a verdict for the user to rule on.

## Output

One line per step reached, then the verdict. Under 200 words.

```
1 Needs to exist?   yes — 11 of 14 signups have no owner [Certain]
2 Already have it?  partly — stage 1 already posts a card per referral; signups use a different form [Certain]
3 Platform does it? yes — HubSpot form follow-up email covers the auto-reply [Likely: check the form's settings]
→ Verdict: no new workflow. Turn on the form's follow-up email; add one Slack node to <workflow>.
```
