#!/usr/bin/env python3
"""Tests for delete-guard.py, the delete check (hook H5).

Right answers:
- Rule 10 (rules.md): Claude never deletes; in the user's sessions a delete asks them, in an agent session
  (CLAUDE_AGENT=1) it is refused.
- The H5 cases below are copied from the work repo's .claude/hooks/agent-guard-check.py (the loop's buildspec,
  Design > Hooks), where they passed before the move. Same command, same expected decision.
- The user's ruling, 2026-11-10: the master runs from ~/.claude/settings.json, so a delete in any other session
  asks. A project may keep a copy (.claude/rules-copy/hooks/delete-guard.py) and its agent-guard.py runs it there.
  Inside that project the user hook stays silent, so the user gets one prompt, not two; if the project's copy
  is missing, the user hook checks the delete itself.
Run: python3 hooks/tests/test_delete_guard.py   (exit 0 = all pass)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "delete-guard.py"


def bash(cmd):
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


def mcp(tool, **kw):
    return {"tool_name": tool, "tool_input": kw}


# (label, event, expected in the user's session, expected in an agent session); None = allowed (no output)
CASES = [
    # from agent-guard-check.py, "# H5 deletes"
    ("rm file", bash("rm notes.md"), "ask", "deny"),
    ("rm -rf after cd", bash("cd x && rm -rf build"), "ask", "deny"),
    ("git rm", bash("git rm -r .claude/skills/x"), "ask", "deny"),
    ("git clean", bash("git clean -fd"), "ask", "deny"),
    ("find -delete", bash("find . -name '*.tmp' -delete"), "ask", "deny"),
    ("xargs rm", bash("ls | xargs rm"), "ask", "deny"),
    ("bash -c rm", bash('bash -c "rm -rf build"'), "ask", "deny"),
    ("sh -c rm in quotes", bash("sh -c 'cd x && rm notes.md'"), "ask", "deny"),
    ("eval rm", bash('eval "rm notes.md"'), "ask", "deny"),
    ("ssh rm", bash("ssh box 'rm -rf /opt/n8n'"), "ask", "deny"),
    ("quoted rm word", bash('"rm" notes.md'), "ask", "deny"),
    ("rm quoted file", bash('rm "my notes.md"'), "ask", "deny"),
    ("git branch -D", bash("git branch -D old"), "ask", "deny"),
    ("push --delete", bash("git push origin --delete old"), "ask", "deny"),
    ("hubspot write", mcp("mcp__claude_ai_HubSpot__manage_crm_objects", updateRequest={}), None, None),
    ("n8n archive", mcp("mcp__claude_ai_n8n__archive_workflow", workflowId="x"), "ask", "deny"),
    ("drive trash", mcp("mcp__claude_ai_Google_Drive__trash_file", fileId="x"), "ask", "deny"),
    ("lemlist merge", mcp("mcp__claude_ai_Lemlist__merge_contacts"), "ask", "deny"),
    ("instantly bulk delete", mcp("mcp__claude_ai_Instantly__leads_bulk_delete"), "ask", "deny"),
    ("sql delete", mcp("mcp__claude_ai_Supabase__execute_sql", query="DELETE FROM leads WHERE 1=1"), "ask", "deny"),
    ("sql select", mcp("mcp__claude_ai_Supabase__execute_sql", query="select count(*) from leads"), None, None),
    ("sql update no where", mcp("mcp__claude_ai_Supabase__execute_sql", query="update person set email = null"), None, "deny"),
    ("sql update no where, 2nd stmt", mcp("mcp__claude_ai_Supabase__execute_sql",
        query="update person set email_status='valid' where id=1; UPDATE public.person SET email=null"), None, "deny"),
    ("sql update with where", mcp("mcp__claude_ai_Supabase__execute_sql",
        query="update person set email_status = 'review' where id in (1,2)"), None, None),
    ("sql insert", mcp("mcp__claude_ai_Supabase__execute_sql", query="insert into person (id) values (1)"), None, None),
    ("sql upsert", mcp("mcp__claude_ai_Supabase__execute_sql",
        query="insert into person (id, email) values (1, 'a') on conflict (id) do update set email = excluded.email"), None, None),
    # not deletes: quoted text is data (agent-guard.py's strip_quoted note: `grep "git\|rm"` once asked the user)
    ("grep pattern", bash('grep -n "git\\|rm" notes.md'), None, None),
    ("commit message", bash('git commit -m "rm the old copy"'), None, None),
    ("plain push", bash("git push -u origin fix/x"), None, None),
    ("read file", {"tool_name": "Read", "tool_input": {"file_path": "/x"}}, None, None),
    ("gmail draft", mcp("mcp__claude_ai_Gmail__create_draft", to=["a@example.com"]), None, None),
]


def edit(tool, path):
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    return {"tool_name": tool, "tool_input": {key: path}}


R = "/home/me/Documents/rex-rules-share/01-rules/"
# Rules guard. Right answers: any write to <RULES_REPO>/01-rules/ (rules.md, voice.md, persona.md) asks the
# user in their session and is refused in an agent session.
# Reading those files, or writing anywhere else, is not this guard's business.
RULES_CASES = [
    ("edit voice.md", edit("Edit", R + "voice.md"), "ask", "deny"),
    ("write rules.md", edit("Write", R + "rules.md"), "ask", "deny"),
    ("multiedit persona.md", edit("MultiEdit", R + "persona.md"), "ask", "deny"),
    ("edit in a worktree", edit("Edit", "/home/me/Documents/rex-rules-share/.claude/worktrees/x/01-rules/rules.md"),
     "ask", "deny"),
    ("relative path", edit("Edit", "01-rules/voice.md"), "ask", "deny"),
    ("sed -i", bash("sed -i '' 's/a/b/' 01-rules/voice.md"), "ask", "deny"),
    ("append redirect", bash("echo x >> ~/Documents/rex-rules-share/01-rules/rules.md"), "ask", "deny"),
    ("cp into rules", bash("cp /tmp/v.md 01-rules/voice.md"), "ask", "deny"),
    ("tee into rules", bash("echo x | tee 01-rules/persona.md"), "ask", "deny"),
    ("python write_text", bash("python3 -c \"open('01-rules/voice.md','w').write('x')\""), "ask", "deny"),
    # not writes to the rules
    ("read rules", {"tool_name": "Read", "tool_input": {"file_path": R + "voice.md"}}, None, None),
    ("cat rules", bash("cat 01-rules/voice.md"), None, None),
    ("grep rules, stderr redirect", bash("grep -n ban 01-rules/voice.md 2>/dev/null"), None, None),
    ("cp out of rules", bash("cp 01-rules/voice.md /tmp/v.md"), None, None),
    ("commit message names rules", bash('git commit -m "docs: 01-rules/voice.md slot"'), None, None),
    ("edit a skill", edit("Edit", "/home/me/Documents/rex-rules-share/02-skills/checkpoint/SKILL.md"), None, None),
    ("edit decrees", edit("Edit", "/home/me/Documents/work/DECISIONS.md"), None, None),
    ("edit another repo's 01-rules", edit("Edit", "/home/me/code/other/01-rules/x.md"), None, None),
]


def run_hook(event, agent=False, project_dir=None):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_AGENT", "CLAUDE_PROJECT_DIR")}
    if agent:
        env["CLAUDE_AGENT"] = "1"
    if project_dir:
        env["CLAUDE_PROJECT_DIR"] = str(project_dir)
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), env=env,
                       capture_output=True, text=True)
    if p.returncode != 0:
        return "exit %d: %s" % (p.returncode, p.stderr.strip())
    if not p.stdout.strip():
        return None
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"]


def project(with_agent_guard, with_copy):
    d = Path(tempfile.mkdtemp())
    if with_agent_guard:
        (d / ".claude/hooks").mkdir(parents=True)
        (d / ".claude/hooks/agent-guard.py").write_text("# stand-in\n")
    if with_copy:
        (d / ".claude/rules-copy/hooks").mkdir(parents=True)
        (d / ".claude/rules-copy/hooks/delete-guard.py").write_text("# stand-in\n")
    return d


class Decisions(unittest.TestCase):
    def test_each_case_user_and_agent(self):
        fails = []
        for label, event, user, agent in CASES:
            got_user, got_agent = run_hook(event), run_hook(event, agent=True)
            if got_user != user:
                fails.append("%s: user session expected %s, got %s" % (label, user, got_user))
            if got_agent != agent:
                fails.append("%s: agent session expected %s, got %s" % (label, agent, got_agent))
        self.assertEqual(fails, [], "\n".join(fails))


class RulesGuard(unittest.TestCase):
    def test_each_case_rules_user_and_agent(self):
        fails = []
        for label, event, user, agent in RULES_CASES:
            got_user, got_agent = run_hook(event), run_hook(event, agent=True)
            if got_user != user:
                fails.append("%s: user session expected %s, got %s" % (label, user, got_user))
            if got_agent != agent:
                fails.append("%s: agent session expected %s, got %s" % (label, agent, got_agent))
        self.assertEqual(fails, [], "\n".join(fails))


class WhereItRuns(unittest.TestCase):
    def test_other_session_asks(self):
        self.assertEqual(run_hook(bash("rm notes.md"), project_dir=project(False, False)), "ask")

    def test_project_session_leaves_it_to_agent_guard(self):
        self.assertIsNone(run_hook(bash("rm notes.md"), project_dir=project(True, True)))

    def test_project_without_its_copy_still_asks(self):
        self.assertEqual(run_hook(bash("rm notes.md"), project_dir=project(True, False)), "ask")

    def test_bad_input_agent_refused(self):
        env = dict(os.environ, CLAUDE_AGENT="1")
        p = subprocess.run([sys.executable, str(HOOK)], input="not json", env=env, capture_output=True, text=True)
        self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")


class ImportAPI(unittest.TestCase):
    """A project's agent-guard.py loads this file and calls decide(event, agent)."""
    def test_decide_importable(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("delete_guard", HOOK)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.decide(bash("rm x"), False)[0], "ask")
        self.assertEqual(mod.decide(bash("rm x"), True)[0], "deny")
        self.assertIsNone(mod.decide(bash("ls"), False))


if __name__ == "__main__":
    unittest.main()
