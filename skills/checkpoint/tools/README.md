# Checkpoint tools

Scripts the checkpoint skill runs. Tests: `../tests/`, one file per tool
(`python3 ../tests/test_<name>.py`, exit 0 = all pass). Both need only the Python that ships with macOS.

| Tool | What it does | Step | Writes |
|---|---|---|---|
| `push-stops.py` | Checks staged files before the auto-push: page changes, files another session is editing, the branch guard. | 9 | nothing |
| `worktree-list.py` | Lists extra git worktrees as REMOVE or KEEP and prints the commands for the user. Removes nothing. | 9 | nothing |

The graph and embed commands of Step 6 are not shipped here. Name your own in the profile, or leave those rows
out and the checkpoint writes `graph: none`.
