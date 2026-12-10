# 10 — Subagents

**What it does:** Named helper agents Claude can start for one narrow job, each with its own instructions and tools.

**What goes in it:** One file per agent: its name, when to use it, which tools it may use, and what it hands back.

**Why this folder has only a README:** I have none yet.

**Example (made up):**

```markdown
---
name: fact-checker
description: Checks every number in a draft against its source file. Read only.
tools: Read, Grep
---
For each number in the draft, find its source. Report number, source, match or not.
```

**How to fill yours:** make one only after you have given Claude the same brief three times.
