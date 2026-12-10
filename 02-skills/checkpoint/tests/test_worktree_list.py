#!/usr/bin/env python3
"""Tests for worktree-list.py, the checkpoint's list of extra worktrees the user can remove.

Right answers from the owner's ruling: list a worktree for removal only when its commit is
already on main, it has 0 uncommitted files, no program is running inside it, and no file in it changed in
the last hour. Claude lists; the user runs every remove. A worktree that holds another
worktree is kept, because removing it deletes the inner one (e.g. one build worktree nested inside another).
Run: python3 tests/test_worktree_list.py   (exit 0 = all pass)
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "worktree-list.py"
OLD = time.time() - 7200  # two hours ago: older than the one-hour idle rule


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def age(path):
    """Set every file and folder under path to two hours old, so the idle rule passes."""
    for root, dirs, files in os.walk(path):
        for n in dirs + files:
            os.utime(os.path.join(root, n), (OLD, OLD), follow_symlinks=False)
    os.utime(path, (OLD, OLD))


def make_repo():
    repo = Path(tempfile.mkdtemp()).resolve()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "t@t")
    git(repo, "config", "user.name", "t")
    (repo / "SCOPE.md").write_text("start\n")
    git(repo, "add", "SCOPE.md")
    git(repo, "commit", "-qm", "init")
    return repo


def add_worktree(repo, name, branch=None):
    path = repo / ".claude" / "worktrees" / name
    if branch:
        git(repo, "worktree", "add", "-q", str(path), "-b", branch)
    else:
        git(repo, "worktree", "add", "-q", "--detach", str(path))
    age(path)
    return path


def run(repo, cwds=""):
    env = dict(os.environ, WORKTREE_LIST_CWDS=cwds)
    p = subprocess.run([sys.executable, str(SCRIPT), str(repo)], capture_output=True, text=True, env=env)
    return p.returncode, p.stdout


class WorktreeList(unittest.TestCase):
    def test_merged_clean_idle_branch_is_listed_with_commands(self):
        repo = make_repo()
        wt = add_worktree(repo, "done", "feat/done")
        code, out = run(repo)
        self.assertEqual(code, 0, out)
        self.assertIn("REMOVE .claude/worktrees/done", out)
        self.assertIn(f"git -C {repo} worktree remove {wt}", out)
        self.assertIn(f"git -C {repo} branch -d feat/done", out)
        self.assertIn(f"git -C {repo} worktree prune", out)

    def test_detached_merged_worktree_has_no_branch_command(self):
        repo = make_repo()
        wt = add_worktree(repo, "ckpt")
        code, out = run(repo)
        self.assertIn("REMOVE .claude/worktrees/ckpt", out)
        self.assertIn(f"worktree remove {wt}", out)
        self.assertNotIn("branch -d", out)

    def test_uncommitted_file_is_kept(self):
        repo = make_repo()
        wt = add_worktree(repo, "dirty", "feat/dirty")
        (wt / "SCOPE.md").write_text("start\nedit\n")
        age(wt)
        code, out = run(repo)
        self.assertIn("KEEP .claude/worktrees/dirty", out)
        self.assertIn("unsaved", out)
        self.assertNotIn("worktree remove", out)

    def test_commit_not_on_main_is_kept(self):
        repo = make_repo()
        wt = add_worktree(repo, "ahead", "feat/ahead")
        (wt / "a.md").write_text("x\n")
        git(wt, "add", "a.md")
        git(wt, "commit", "-qm", "work")
        age(wt)
        code, out = run(repo)
        self.assertIn("KEEP .claude/worktrees/ahead", out)
        self.assertIn("not on main: 1 commit", out)
        self.assertNotIn("worktree remove", out)

    def test_file_changed_in_last_hour_is_kept(self):
        repo = make_repo()
        wt = add_worktree(repo, "recent", "feat/recent")
        os.utime(wt / "SCOPE.md", None)  # now
        code, out = run(repo)
        self.assertIn("KEEP .claude/worktrees/recent", out)
        self.assertIn("changed in the last hour", out)

    def test_locked_worktree_is_kept(self):
        repo = make_repo()
        wt = add_worktree(repo, "locked", "feat/locked")
        git(repo, "worktree", "lock", str(wt))
        code, out = run(repo)
        self.assertIn("KEEP .claude/worktrees/locked", out)
        self.assertIn("locked", out)
        self.assertNotIn("worktree remove", out)

    def test_program_running_inside_is_kept(self):
        repo = make_repo()
        wt = add_worktree(repo, "busy", "feat/busy")
        code, out = run(repo, cwds=str(wt / "Projects"))
        self.assertIn("KEEP .claude/worktrees/busy", out)
        self.assertIn("a program is running in it", out)

    def test_worktree_holding_another_worktree_is_kept(self):
        repo = make_repo()
        outer = add_worktree(repo, "outer", "feat/outer")
        inner = outer / ".claude" / "worktrees" / "inner"
        git(repo, "worktree", "add", "-q", "--detach", str(inner))
        age(outer)
        code, out = run(repo)
        self.assertIn("KEEP .claude/worktrees/outer", out)
        self.assertIn("holds another worktree", out)
        self.assertNotIn(f"worktree remove {outer}\n", out + "\n")

    def test_no_extra_worktrees(self):
        repo = make_repo()
        code, out = run(repo)
        self.assertEqual(code, 0)
        self.assertIn("no extra worktrees", out)

    def test_main_checkout_is_never_listed(self):
        repo = make_repo()
        add_worktree(repo, "done", "feat/done")
        code, out = run(repo)
        self.assertNotIn(f"worktree remove {repo}\n", out)
        self.assertNotIn("REMOVE .\n", out)


if __name__ == "__main__":
    unittest.main()
