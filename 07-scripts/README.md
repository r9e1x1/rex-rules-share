# 07 — Scripts

**What it does:** Programs that run around Claude: a loop that runs build steps one session at a time, a job that copies the rules into other repos, and the setup script for cloud sessions.

**What goes in it:** One folder per program, each with its own `tests/` folder.

**Why this folder has only a README:** my scripts name my repos, my cloud environment and the token names they use. The ideas are below; the code stays private until each file has had a leak check.

**Example (made up):**

```text
07-scripts/
  loop/    runs the steps of one build file, one Claude session per step,
           and stops on a failed check or a step that needs a person
  copy/    on every push, copies the rules and skills into my other repos
  cloud/   setup script that installs the rules into every cloud session
  share/   the file list and leak check for this public copy
```

**How to fill yours:** find a task you start the same way three times a week. Write the shortest script that starts it, and a test that runs it with a fake Claude.
