#!/usr/bin/env python3
"""Auto-push guard for the checkpoint skill (Step 9).

Usage: push-stops.py [repo]   (default: current folder). Run after staging, before commit.
Looks only at what is staged. Prints one STOP line per reason and exits 1, or prints "ok" and exits 0.
  - page change: a staged page file (html, css, js, ts, jsx, tsx, vue, svelte). Before-and-after
    screenshots go to the user before the commit.
  - another session: a staged file that also has unstaged edits. Someone else is mid-edit in it.
  - branch guard: the repo has .claude/hooks/branch-guard.py, its git check is switched on (core.hooksPath =
    .githooks), and the guard refuses the staged files (e.g. a rule like: decisions on main, build code on a
    branch). Any other repo is not checked.
The third stop, a possible client customer name, is judged by reading the diff (skill Step 9), not here.
Stdlib only.
"""
import os
import subprocess
import sys

PAGE = (".html", ".htm", ".css", ".js", ".mjs", ".ts", ".jsx", ".tsx", ".vue", ".svelte")


def names(repo, *args):
    out = subprocess.run(["git", "-C", repo, "diff", "--name-only", *args],
                         check=True, capture_output=True, text=True).stdout
    return [n for n in out.splitlines() if n]


def main(repo):
    staged = names(repo, "--cached")
    unstaged = set(names(repo))
    stops = [f"STOP page change: {n} (screenshots before commit)" for n in staged if n.lower().endswith(PAGE)]
    stops += [f"STOP another session is editing: {n} has unstaged edits too" for n in staged if n in unstaged]
    guard = os.path.join(repo, ".claude", "hooks", "branch-guard.py")
    hooks = subprocess.run(["git", "-C", repo, "config", "core.hooksPath"], capture_output=True, text=True).stdout
    if staged and os.path.exists(guard) and hooks.strip() == ".githooks":
        p = subprocess.run([sys.executable, guard, repo], capture_output=True, text=True)
        if p.returncode != 0:
            stops += [f"STOP branch guard: {ln}" for ln in (p.stdout + p.stderr).splitlines() if ln.strip()]
    print("\n".join(stops) if stops else "ok")
    return 1 if stops else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
