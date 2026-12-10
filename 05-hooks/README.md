# 05 — Hooks

Scripts Claude Code runs before a tool call. A hook that is not named in `~/.claude/settings.json` never runs.

## delete-guard.py

Stops Claude from deleting anything, or changing your rules, without you.

| What Claude tries | Your session | Agent run (`CLAUDE_AGENT=1`) |
|---|---|---|
| `rm`, `git rm`, `git branch -d`, `find -delete` and other deletes | asks you | refused |
| A connector tool named delete, archive, trash, remove or merge | asks you | refused |
| SQL `DELETE`, `DROP`, `TRUNCATE` | asks you | refused |
| SQL `UPDATE` with no `WHERE` | allowed | refused |
| Any write to `01-rules/` in your clone | asks you | refused |

### Turn it on

1. Open `delete-guard.py`. Set `RULES_REPO` at the top to the folder name of your clone. If you kept the
   name `rex-rules-share`, change nothing.
2. Add this to `~/.claude/settings.json`, with the real path to your clone:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Write|Edit|MultiEdit|NotebookEdit|mcp__.*",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /path/to/rex-rules-share/05-hooks/delete-guard.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

   If the file already has a `hooks` section, add only the object inside `PreToolUse`.
3. Start a new Claude Code session. Settings load at the start.
4. Check the delete guard: ask Claude to run `rm /tmp/test-file`. Claude Code should ask you first.
5. Check the rules guard: ask Claude to add a blank line to `01-rules/rules.md`. Claude Code should ask you
   first. If it edits the file without asking, the matcher is missing the file tools, or `RULES_REPO` does not
   match your folder name.

The matcher must name the file tools (`Write`, `Edit`, `MultiEdit`, `NotebookEdit`). With only `Bash`, the
rules check never sees an edit to `01-rules/`.

### Agent runs

Set `CLAUDE_AGENT=1` in the environment of any script that starts Claude with no person watching. The hook then
refuses instead of asking, because nobody is there to answer.

### Test

```bash
python3 05-hooks/tests/test_delete_guard.py
```

Python 3.9 or later, no packages to install.
