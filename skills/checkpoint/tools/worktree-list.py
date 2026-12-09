#!/usr/bin/env python3
"""Worktree list for the checkpoint skill (Step 9).

Usage: worktree-list.py [repo]   (default: current folder). Reads only; removes nothing; the user runs every remove.
Prints one line per extra worktree, REMOVE or KEEP with the reason, then one block of commands for the user.
A worktree is REMOVE only when all hold:
  - its commit is already on main (origin's default branch, else local main): 0 commits not on main
  - 0 uncommitted or untracked files
  - not locked (Claude Code locks the worktree a running session uses)
  - no program has its working folder inside it (lsof; WORKTREE_LIST_CWDS replaces lsof in tests)
  - no file in it changed in the last hour
  - it holds no other worktree (removing it would delete the inner one)
The main checkout is never listed. Stdlib only.
"""
import os
import subprocess
import sys
import time

HOUR = 3600


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)


def worktrees(repo):
    """Each worktree as a dict: path, head, branch (None when detached), locked."""
    out, cur = [], None
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines() + [""]:
        if line.startswith("worktree "):
            cur = {"path": line[9:], "head": "", "branch": None, "locked": False}
        elif cur is None:
            continue
        elif line.startswith("HEAD "):
            cur["head"] = line[5:]
        elif line.startswith("branch "):
            cur["branch"] = line[7:].removeprefix("refs/heads/")
        elif line == "locked" or line.startswith("locked "):
            cur["locked"] = True
        elif line == "":
            out.append(cur)
            cur = None
    return out


def base_ref(repo):
    r = git(repo, "rev-parse", "--abbrev-ref", "origin/HEAD")
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "main"


def busy_dirs():
    if "WORKTREE_LIST_CWDS" in os.environ:
        return [p for p in os.environ["WORKTREE_LIST_CWDS"].replace(",", "\n").splitlines() if p.strip()]
    try:
        out = subprocess.run(["lsof", "-a", "-d", "cwd", "-Fn"], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None  # unknown: every worktree is kept
    return [ln[1:] for ln in out.splitlines() if ln.startswith("n")]


def inside(path, root):
    return path == root or path.startswith(root.rstrip("/") + "/")


def changed_recently(path, skip):
    cutoff = time.time() - HOUR
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git" and not any(inside(os.path.join(root, d), s) for s in skip)]
        for f in files:
            if f == ".git":
                continue
            try:
                if os.lstat(os.path.join(root, f)).st_mtime > cutoff:
                    return True
            except OSError:
                pass
    return False


def keep_reasons(wt, others, base, busy):
    path = wt["path"]
    reasons = []
    if wt["locked"]:
        reasons.append("locked")
    ahead = git(path, "rev-list", "--count", "HEAD", "--not", base)
    n = int(ahead.stdout.strip()) if ahead.returncode == 0 and ahead.stdout.strip().isdigit() else -1
    if n != 0:
        reasons.append(f"not on main: {n} commit{'s' if n != 1 else ''}" if n > 0 else "not on main: unknown")
    dirty = [ln for ln in git(path, "status", "--porcelain").stdout.splitlines() if ln.strip()]
    if dirty:
        reasons.append(f"unsaved: {len(dirty)} file{'s' if len(dirty) != 1 else ''}")
    nested = [o["path"] for o in others if o["path"] != path and inside(o["path"], path)]
    if nested:
        reasons.append("holds another worktree")
    if busy is None:
        reasons.append("running programs unknown (lsof failed)")
    elif any(inside(b, path) for b in busy):
        reasons.append("a program is running in it")
    if changed_recently(path, nested):
        reasons.append("changed in the last hour")
    return reasons


def main(repo):
    repo = os.path.realpath(repo)
    all_wt = worktrees(repo)
    extra = all_wt[1:]  # the first entry is the main checkout
    if not extra:
        print("no extra worktrees")
        return 0
    main_path = all_wt[0]["path"]
    base, busy = base_ref(repo), busy_dirs()
    lines, cmds = [], []
    for wt in extra:
        rel = os.path.relpath(wt["path"], main_path)
        why = keep_reasons(wt, all_wt, base, busy)
        label = f"branch {wt['branch']}" if wt["branch"] else "no branch"
        if why:
            lines.append(f"KEEP {rel}  ({label}) {'; '.join(why)}")
        else:
            lines.append(f"REMOVE {rel}  ({label}) on main, clean, idle")
            cmds.append(f"git -C {repo} worktree remove {wt['path']}")
            if wt["branch"]:
                cmds.append(f"git -C {repo} branch -d {wt['branch']}")
    print("\n".join(lines))
    if cmds:
        print("\nCommands for you to run:")
        print("\n".join(cmds + [f"git -C {repo} worktree prune"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
