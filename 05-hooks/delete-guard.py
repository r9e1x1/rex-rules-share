#!/usr/bin/env python3
"""Delete guard: PreToolUse hook for Bash and connector (mcp__) tool calls. Rule 10: Claude never deletes.

Master copy. Runs from ~/.claude/settings.json in every session. A project may keep its own copy at
.claude/rules-copy/hooks/delete-guard.py and load it from its own .claude/hooks/agent-guard.py, which calls
decide(). Inside such a project this hook prints nothing, so the user gets one prompt, not two. If that project's
copy is missing, this hook checks the call itself.

| What it catches                                                  | User's session | Agent session (CLAUDE_AGENT=1) |
| rm, rmdir, unlink, shred, truncate, git rm/clean, git branch -d,  | asks           | refused                        |
|   find -delete, -exec rm, git push --delete                      |                |                                |
| connector tools named delete/archive/trash/remove/merge/...      | asks           | refused                        |
| SQL DELETE FROM / DROP / TRUNCATE                                 | asks           | refused                        |
| SQL UPDATE with no WHERE (rewrites every row)                    | allowed        | refused                        |
| a write to <RULES_REPO>/01-rules/ (Edit, Write, sed -i, >, >>,   | asks           | refused                        |
|   tee, cp/mv into it, Python open/write_text)                    |                |                                |

Runs on Bash, mcp__ and the file tools (Edit, Write, MultiEdit, NotebookEdit): the settings.json matcher must name
all of them. Prints nothing when the call is allowed, so normal permission rules still apply.
Test: python3 05-hooks/tests/test_delete_guard.py. Python 3.9 compatible, stdlib only.
"""
import json
import os
import re
import sys

DELETE_VERB = re.compile(r"(^|_)(delete|archive|trash|remove|merge|unsubscribe|purge|wipe|drop)(_|$)")
SQL_DELETE = re.compile(r"\b(delete\s+from|drop\s+(table|schema|database|column)|truncate\s)", re.I)
# An UPDATE with no WHERE rewrites every row, which loses as much as a delete. `ON CONFLICT DO UPDATE`
# is scoped to the conflicting row, so it is not matched.
SQL_UPDATE = re.compile(r"(?<!\bdo )\bupdate\s+[\w.\"]+\s+set\b", re.I)
SQL_WHERE = re.compile(r"\bwhere\b", re.I)

# Shell: a command word at the start of the command or after ; & | ( && || $( sudo xargs
CMD_START = r"(?:^|[;&|(\n]\s*|\$\(\s*|\bsudo\s+|\bxargs\s+(?:-\S+\s+)*)"
SHELL_DELETE = [
    re.compile(CMD_START + r"(rm|rmdir|unlink|shred|truncate)\b"),
    re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(rm|clean)\b"),
    re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?branch\s+(?:\S+\s+)*-(d|D|-delete)\b"),
    re.compile(r"\bfind\b[^;&|]*\s-delete\b"),
    re.compile(r"-exec\s+rm\b"),
]
# Quoted text is usually data (a grep pattern, a commit message), so it is blanked before matching:
# `grep "git\|rm"` once asked the user to approve a delete. Two kinds of quoted text stay, because they run:
# one word with no space or | ; ( ("rm" file), and the script after bash/sh/zsh -c, eval or ssh <host>.
QUOTED = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"")
RUNS_QUOTED = re.compile(r"(\b(?:ba|z)?sh\s+(?:-\w+\s+)*-\w*c\w*|\beval|\bssh\s+(?:-\S+\s+)*\S+)\s*$")
GIT_PUSH = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?push\b([^;&|\n]*)")

# Rules guard: the folder that holds rules.md, voice.md and persona.md. Set RULES_REPO to the folder name of your
# clone. A relative path counts when the call's cwd is unknown or inside that folder, because Claude may be standing
# in the repo.
RULES_REPO = "rex-rules-share"
RULES_ABS = re.compile(re.escape(RULES_REPO) + r"(?:/\.claude/worktrees/[^/]+)?/01-rules/")
RULES_REL = re.compile(r"(?:^|[\s'\"=(])(?:\./)?01-rules/")
RULES_WRITE = [
    re.compile(r"\bsed\s+(?:-\S+\s+)*-i\b[^;&|]*01-rules/"),
    re.compile(r"\bperl\s+-\S*i[^;&|]*01-rules/"),
    re.compile(r">>?\s*['\"]?[^\s;&|'\"]*01-rules/"),
    re.compile(r"\btee\b[^;&|]*01-rules/"),
    re.compile(r"\b(?:cp|mv|rsync|install)\b[^;&|]*\s['\"]?[^\s;&|'\"]*01-rules/[^\s;&|'\"]*['\"]?\s*(?:$|[;&|])"),
    re.compile(r"open\([^)]*01-rules/[^)]*,\s*['\"][wa]"),
    re.compile(r"01-rules/[^\s;&|)]*['\"]?\)?\.write_(?:text|bytes)\("),
]
RULES_REASON = "Rules guard: this changes your rules in %s/01-rules/. You approve each change." % RULES_REPO
FILE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def rules_path(path, cwd):
    if RULES_ABS.search(path):
        return True
    if not path.startswith("/") and not path.startswith("~") and RULES_REL.search(" " + path):
        return not cwd or RULES_REPO in cwd
    return False


def check_rules(event, agent):
    """Return (decision, reason) when the call writes to the rules folder, else None."""
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    cwd = str(event.get("cwd", ""))
    if tool in FILE_TOOLS:
        path = str(tool_input.get("file_path") or tool_input.get("notebook_path") or "")
        if rules_path(path, cwd):
            return ("deny" if agent else "ask"), RULES_REASON
    elif tool == "Bash":
        cmd = str(tool_input.get("command", ""))
        if "01-rules/" in cmd and (RULES_ABS.search(cmd) or not cwd or RULES_REPO in cwd):
            if any(pat.search(cmd) for pat in RULES_WRITE):
                return ("deny" if agent else "ask"), RULES_REASON
    return None


# A project that runs this check itself, from its own copy (its agent-guard.py loads the copy)
PROJECT_GUARD = os.path.join(".claude", "hooks", "agent-guard.py")
PROJECT_COPY = os.path.join(".claude", "rules-copy", "hooks", "delete-guard.py")


def strip_quoted(cmd):
    out, last = [], 0
    for m in QUOTED.finditer(cmd):
        body = m.group(0)[1:-1]
        if RUNS_QUOTED.search(cmd[:m.start()]):
            body = "; " + body + " ;"
        elif re.search(r"[\s|;&()]", body):
            body = '""'
        out.append(cmd[last:m.start()] + body)
        last = m.end()
    return "".join(out) + cmd[last:]


def push_deletes_branch(args):
    tokens = args.split()
    return "--delete" in tokens or "-d" in tokens or any(t.startswith(":") for t in tokens)


def check_bash(cmd, agent):
    """Return (decision, reason) or None."""
    for m in GIT_PUSH.finditer(cmd):
        if push_deletes_branch(m.group(1)):
            return ("deny" if agent else "ask"), "H5: this push deletes a remote branch."
    bare = strip_quoted(cmd)
    for pat in SHELL_DELETE:
        if pat.search(bare):
            return ("deny" if agent else "ask"), "H5: this command deletes files. Rule 10: Claude hands the user the command."
    return None


def check_tool(action, tool_input, agent):
    """action = the tool name after mcp__<server>__. Return (decision, reason) or None."""
    if DELETE_VERB.search(action):
        return ("deny" if agent else "ask"), "H5: this tool deletes, archives or merges. Rule 10: the user runs deletes."
    if action in ("execute_sql", "apply_migration"):
        sql = str(tool_input.get("query", "")) + " " + str(tool_input.get("sql", ""))
        if SQL_DELETE.search(sql):
            return ("deny" if agent else "ask"), "H5: this SQL deletes rows or drops a table."
        if agent and any(SQL_UPDATE.search(s) and not SQL_WHERE.search(s) for s in sql.split(";")):
            return "deny", "H5: this UPDATE has no WHERE, so it changes every row. Scope it to the rows you mean."
    return None


def decide(event, agent):
    rules = check_rules(event, agent)
    if rules:
        return rules
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    if tool == "Bash":
        return check_bash(str(tool_input.get("command", "")), agent)
    if tool.startswith("mcp__"):
        parts = tool.split("__")
        if len(parts) >= 3:
            return check_tool(parts[-1], tool_input, agent)
    return None


def project_checks_itself():
    root = os.environ.get("CLAUDE_PROJECT_DIR", "")
    return bool(root) and os.path.isfile(os.path.join(root, PROJECT_GUARD)) \
        and os.path.isfile(os.path.join(root, PROJECT_COPY))


def main():
    agent = os.environ.get("CLAUDE_AGENT") == "1"
    try:
        if project_checks_itself():
            sys.exit(0)
        result = decide(json.load(sys.stdin), agent)
    except Exception as exc:  # a broken hook must not let an agent through
        result = ("deny", "delete-guard failed: %s" % exc) if agent else None
    if result:
        decision, reason = result
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }}))
    sys.exit(0)


if __name__ == "__main__":
    main()
