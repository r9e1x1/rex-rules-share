#!/usr/bin/env python3
"""Tests for push-stops.py, the checkpoint's auto-push guard (checkpoint v2 build step 7).

Right answers from the owner's spec: the checkpoint pushes without asking, but stops on
(1) a page change — before/after screenshots are wanted before the commit — and
(2) a file another session is editing. (3) A possible client customer name is judged by reading the diff,
not by this script.
Run: python3 tests/test_push_stops.py   (exit 0 = all pass)
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "push-stops.py"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def make_repo():
    repo = Path(tempfile.mkdtemp())
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@t")
    git(repo, "config", "user.name", "t")
    for name in ("SCOPE.md", "TASKS.md", "page.html"):
        (repo / name).write_text("start\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "init")
    return repo


def run(repo):
    p = subprocess.run([sys.executable, str(SCRIPT), str(repo)], capture_output=True, text=True)
    return p.returncode, p.stdout


class PushStops(unittest.TestCase):
    def test_markdown_only_passes(self):
        repo = make_repo()
        (repo / "SCOPE.md").write_text("start\nnew status\n")
        git(repo, "add", "SCOPE.md")
        code, out = run(repo)
        self.assertEqual(code, 0, out)

    def test_page_change_stops(self):
        repo = make_repo()
        (repo / "page.html").write_text("start\n<p>new</p>\n")
        git(repo, "add", "page.html")
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertIn("page change", out)
        self.assertIn("page.html", out)

    def test_new_stylesheet_stops(self):
        repo = make_repo()
        (repo / "site.css").write_text("body{}\n")
        git(repo, "add", "site.css")
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertIn("site.css", out)

    def test_file_with_other_unstaged_edits_stops(self):
        repo = make_repo()
        (repo / "TASKS.md").write_text("start\nmine\n")
        git(repo, "add", "TASKS.md")
        (repo / "TASKS.md").write_text("start\nmine\nanother session\n")
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertIn("another session", out)
        self.assertIn("TASKS.md", out)

    def test_unstaged_edits_in_a_file_not_being_committed_pass(self):
        repo = make_repo()
        (repo / "SCOPE.md").write_text("start\nmine\n")
        git(repo, "add", "SCOPE.md")
        (repo / "TASKS.md").write_text("start\nsomeone else\n")
        code, out = run(repo)
        self.assertEqual(code, 0, out)

    def test_nothing_staged_passes(self):
        repo = make_repo()
        code, out = run(repo)
        self.assertEqual(code, 0, out)


def add_guard(repo, refuses, switched_on=True):
    """A stand-in for the workspace's branch guard (decisions on main, build code on a branch):
    a repo that has .claude/hooks/branch-guard.py AND has the git check switched on (core.hooksPath = .githooks)
    gets its refusal as a checkpoint stop. A repo can hold the guard before switching it on,
    so a guard that is not switched on is not run."""
    guard = repo / ".claude" / "hooks" / "branch-guard.py"
    guard.parent.mkdir(parents=True)
    body = 'print("REFUSED code on main: tools/a.py"); raise SystemExit(1)' if refuses else 'print("ok")'
    guard.write_text(body + "\n")
    git(repo, "add", ".claude")
    git(repo, "commit", "-qm", "guard")
    if switched_on:
        git(repo, "config", "core.hooksPath", ".githooks")


class BranchGuardStop(unittest.TestCase):
    def test_guard_refusal_stops(self):
        repo = make_repo()
        add_guard(repo, refuses=True)
        (repo / "SCOPE.md").write_text("start\nnew\n")
        git(repo, "add", "SCOPE.md")
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertIn("branch guard", out)
        self.assertIn("tools/a.py", out)

    def test_guard_ok_passes(self):
        repo = make_repo()
        add_guard(repo, refuses=False)
        (repo / "SCOPE.md").write_text("start\nnew\n")
        git(repo, "add", "SCOPE.md")
        code, out = run(repo)
        self.assertEqual(code, 0, out)

    def test_guard_not_switched_on_is_not_run(self):
        repo = make_repo()
        add_guard(repo, refuses=True, switched_on=False)
        (repo / "SCOPE.md").write_text("start\nnew\n")
        git(repo, "add", "SCOPE.md")
        code, out = run(repo)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
