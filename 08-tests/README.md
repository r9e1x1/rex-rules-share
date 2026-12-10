# 08 — Tests

**What it does:** Tests that cover the whole repo, not one part: every path the settings name exists, the README names every folder, and one runner that CI calls before anything is copied out.

**What goes in it:** A `run_ci.py` that runs every test file or names why it skips one, plus repo-wide checks.

**Why this folder has only a README:** my repo-wide tests read my machine's paths and my private projects.

**Example (made up):**

```text
PASS 05-hooks/tests/test_delete_guard.py   0.2s
PASS 02-skills/checkpoint/tests/test_push_stops.py
SKIP 08-tests/test_paths.py   reads ~/.claude on my machine
all 16 passed
```

**How to fill yours:** start with one test: every path your settings file names exists. Add one each time something breaks because a file moved.
