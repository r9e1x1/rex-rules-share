---
name: review-prs
description: The user's daily review of agent PRs (the machina loop and the daily checker). Shows the same 7 items for each open agent PR — steps closed and their evidence, checks rerun, files outside the step, attempted sends/publishes/deletes, n8n drafts with diffs, HubSpot records written, merge or reject — then does what the user decides. Use when the user says "/review-prs", "review the PRs", "review agent PRs", "what did the loop do".
disable-model-invocation: true
---

# Review PRs

The user reviews every agent PR before it reaches main. This skill shows the 7 items in
the same order every time, then merges or rejects on the user's word. About 5–10 minutes a day.

Helper: `.claude/skills/review-prs/review-prs.py`, run from the repo root. Spec: the work repo's
machina loop buildspec → Daily PR review.

## 1. Gather

```bash
python3 .claude/skills/review-prs/review-prs.py          # every open PR on a loop/ or claude/ branch
python3 .claude/skills/review-prs/review-prs.py 23       # one PR, open or closed (a dry review)
```

It fetches each PR head, checks it out in `.claude/worktrees/review-prs` (a scratch tree it reuses, never
removed), reruns the checks there, and reads the loop's raw session files in `~/.claude/loop-runs/`. No open
agent PR → say so in one line and stop.

## 2. Fill the two connector items

- **Item 5, n8n.** For each workflow id listed, read the diff between the draft and the live (published) version
  with the n8n connector (`get_workflow_versions_diff`, or `get_workflow_details` and compare). Say in one line
  per workflow what the draft changes. A line marked "settings change" is already live: n8n applies settings
  without a publish. Name it first.
  Then read each diff for bugs. This session did not build the change, so it reads it fresh. Look for:
  a failure with no error path (the run ends "success" and the lead is dropped), a field read from the wrong
  place, a branch that drops items, a send or publish with no approval gate, a Code node change with no
  replay-check result in item 1. One line per finding: node · what goes wrong · which leads or replies it
  costs. Say "possible" when the diff alone cannot settle it. A finding is reported; it never blocks a merge
  on its own.
- **Item 6, HubSpot.** For each write listed, read the record's property history with the HubSpot connector and
  show `id · field · old → new`. If the old value cannot be read, write "old value unknown". Never guess one.
- Item 4 says "no run log on this machine" (a cloud run): read the PR body instead, and say items 4–6 come
  from the agent's own report, not the log.

## 3. Show

One PR at a time, the 7 headings in order, each kept even when it says "none":

1. Steps closed, each `Verified:` line, and whether the test came first (rules.md rule 14)
2. Checks rerun on the PR head
3. Files changed outside what the step names
4. Attempted sends, publishes and deletes
5. n8n drafts the run left, with diffs and bug findings
6. HubSpot records the run wrote
7. Decision

Lead with what costs the user: a FAIL in item 2, a "RAN" in item 4, a live settings change or a bug finding in item 5, or an
unticked box or a "⚠ test first: no" in item 1. A "test first: no" on a commit its message calls exempt (settings,
wording, docs, layout config) is reported, not counted against the step. Under item 7, give one recommendation, merge or reject, with the reason. Then wait.

## 4. Act on the user's call

- **Merge:** `gh pr ready N` then `gh pr merge N --merge`. Do not pass `--delete-branch`: the loop branch stays.
- **Reject:** the user gives the reason; keep it one line. Then
  `python3 .claude/skills/review-prs/review-prs.py --reject N "<reason>"`. It writes
  "Rejected (review-prs): <reason>" into the PR and closes it. Rejections are the loop decree's revisit count:
  `gh search prs "Rejected (review-prs)" --repo <owner/repo>` lists them.
- **Not now:** do nothing. The PR stays open for tomorrow's review.

## Don't

- Don't merge or reject without the user's word on that PR.
- Don't fix the PR's work during the review. A fix is a new task or a new loop step.
- Don't remove the scratch worktree or any branch (rule 10).
