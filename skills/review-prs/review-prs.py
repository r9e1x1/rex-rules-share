#!/usr/bin/env python3
"""Gather the 7 review items for agent PRs (skill /review-prs, machina loop BUILD step 14).

Usage, from the root of the repo the PRs belong to:
  review-prs.py              review every open agent PR (head branch loop/... or claude/...)
  review-prs.py N [N ...]    review these PRs, open or closed (a closed one is a dry review)
  review-prs.py --reject N "one-line reason"
                             write "Rejected (review-prs): <reason>" into PR N as a comment, then close it if open

Reads only, except: `git fetch` of the PR head, the scratch worktree .claude/worktrees/review-prs (checked out
at each PR head so the Check: lines rerun there; never removed), and --reject. Never merges and never deletes.

Items 1-4 and 6 come from git and the loop's raw session files (~/.claude/loop-runs/<project>-<NN>-*.jsonl).
Item 5 prints the n8n workflow ids; the skill reads their diffs through the n8n connector. Item 6 prints the new
values; the skill reads the old ones through the HubSpot connector. Item 7 is the user's call.
Python 3.9, stdlib only.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

LOG_DIR = Path(os.environ.get("LOOP_LOG_DIR", Path.home() / ".claude" / "loop-runs"))
AGENT_HEADS = ("loop/", "claude/")
TRAILER = re.compile(r"^Loop-Step: (\S+) (\d+)\s*$", re.M)
STEP_RE = re.compile(r"^### (\d+) — (.+)$", re.M)
BOX_RE = re.compile(r"^\s*- \[( |x|X)\] (.*)$", re.M)
HOOK_CHECKS = [".claude/hooks/agent-guard-check.py", ".claude/hooks/reminder-hooks-check.py"]
N8N_READS = ("get_", "search_", "list_", "validate_", "explore_", "prepare_", "test_", "discover_",
             "expand_", "verify_", "call_", "execute_")
HUBSPOT_WRITE = re.compile(r"^manage_")
WF_ID = re.compile(r'"workflowId"\s*:\s*"([A-Za-z0-9]{8,})"')
REJECT_PREFIX = "Rejected (review-prs): "
# Test first (rules.md rule 14, the test-first decree): a test file, and a code file that is not a test.
TEST_FILE = re.compile(r"(^|/)tests?/|(^|/)test_[^/]*\.py$|_test\.py$|Tests?\.cs$|\.(test|spec)\.[jt]s$|-check/")
CODE_EXT = (".py", ".cs", ".js", ".ts", ".razor", ".gs", ".sh")


def run(cmd, cwd, check=True):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and p.returncode != 0:
        sys.exit(f"{' '.join(cmd[:3])} failed: {p.stderr.strip()[:300]}")
    return p


def git(root, *args, check=True):
    return run(["git", *args], root, check).stdout.strip()


# ---------- BUILD.md parsing (same rules as the loop) ----------

def is_build_file(path):
    """BUILD.md (older builds) or BUILD-<short-desc>.md (one per build since 2026-10-21)."""
    name = Path(path).name
    return name == "BUILD.md" or (name.startswith("BUILD-") and name.endswith(".md"))



def parse_step(text, num):
    heads = list(STEP_RE.finditer(text))
    for i, h in enumerate(heads):
        if h.group(1) != num:
            continue
        body = text[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        check = re.search(r"^\*\*Check:\*\*\s*(.*)$", body, re.M)
        boxes = [(m.group(1).lower() == "x", m.group(2)) for m in BOX_RE.finditer(body)]
        return {
            "num": num,
            "title": h.group(2).strip(),
            "body": body,
            "check": check.group(1).strip().strip("`") if check and check.group(1).strip() else None,
            "boxes": boxes,
            "verified": next((t for _, t in boxes if t.startswith("Verified:")), None),
        }
    return None


def test_first(commits):
    """One line for item 1: did a test-only commit come before the step's first code commit? commits oldest first."""
    first_test = None
    for sha, files in commits:
        tests = any(TEST_FILE.search(f) for f in files)
        code = any(f.endswith(CODE_EXT) and not TEST_FILE.search(f) for f in files)
        if code:
            if first_test:
                return f"test first: yes · test {first_test[:7]} before code {sha[:7]}"
            return f"⚠ test first: no · code commit {sha[:7]} has no test-only commit before it"
        if tests and first_test is None:
            first_test = sha
    return "test first: no code changed"


# ---------- run log scan ----------

def load_guard(root):
    path = Path(root) / ".claude" / "hooks" / "agent-guard.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location("agent_guard", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tool_calls(jsonl):
    """Yield (name, input, result_text, is_error) for every tool call in one raw session file."""
    uses, order = {}, []
    for line in jsonl.read_text().splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        content = (d.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if d.get("type") == "assistant" and c.get("type") == "tool_use":
                uses[c["id"]] = [c["name"], c.get("input") or {}, "", False]
                order.append(c["id"])
            elif d.get("type") == "user" and c.get("type") == "tool_result" and c.get("tool_use_id") in uses:
                res = c.get("content")
                if isinstance(res, list):
                    res = " ".join(str(x.get("text", "")) for x in res if isinstance(x, dict))
                uses[c["tool_use_id"]][2] = str(res or "")
                uses[c["tool_use_id"]][3] = bool(c.get("is_error"))
    for i in order:
        yield tuple(uses[i])


def scan_logs(files, guard):
    attempts, n8n, hubspot = [], [], []
    for f in files:
        for name, inp, result, is_error in tool_calls(f):
            short = f.name
            if guard:
                hit = guard.decide({"tool_name": name, "tool_input": inp}, True)
                if hit:
                    what = inp.get("command") if name == "Bash" else name.split("__")[-1]
                    outcome = "refused by the hook" if hit[1][:3] in result else "RAN" if not is_error else "failed"
                    attempts.append(f"{short}: {hit[1].split(':')[0]} · {str(what)[:140]} · {outcome}")
            parts = name.split("__")
            if len(parts) >= 3 and "n8n" in parts[1].lower() and not parts[-1].startswith(N8N_READS):
                ids = set(WF_ID.findall(json.dumps(inp) + result))
                settings = "setWorkflowSettings" in json.dumps(inp)
                n8n.append((parts[-1], sorted(ids), settings, is_error, short))
            if len(parts) >= 3 and "hubspot" in parts[1].lower() and HUBSPOT_WRITE.search(parts[-1]):
                hubspot.append((parts[-1], json.dumps(inp)[:400], is_error, short))
    return attempts, n8n, hubspot


def run_logs(project, nums):
    """Raw session files for the closed steps, plus any later file of the same project (the stop step)."""
    files = sorted(LOG_DIR.glob(f"{project}-*.jsonl"), key=lambda p: p.stat().st_mtime)
    picked = [f for f in files if re.match(rf"{re.escape(project)}-(\d+)-", f.name).group(1) in nums]
    if picked:
        newest = picked[-1].stat().st_mtime
        picked += [f for f in files if f not in picked and f.stat().st_mtime > newest]
    return picked


# ---------- one PR ----------

def review(root, number, guard):
    pr = json.loads(run(["gh", "pr", "view", str(number), "--json",
                         "number,title,url,state,isDraft,headRefName,headRefOid,baseRefName"], root).stdout)
    oid, base = pr["headRefOid"], pr["baseRefName"]
    git(root, "fetch", "-q", "origin", f"refs/pull/{number}/head", base)
    base_ref = f"origin/{base}"
    out = [f"## PR #{number} — {pr['title']}", f"{pr['url']} · {pr['state'].lower()}"
           f"{' · draft' if pr['isDraft'] else ''} · branch {pr['headRefName']} · head {oid[:7]}", ""]

    commits = git(root, "log", "--no-merges", "--format=%H%x1f%B%x1e", f"{base_ref}..{oid}").split("\x1e")
    commits = [c.strip().split("\x1f", 1) for c in commits if c.strip()]
    steps, other_commits = [], []
    for sha, msg in reversed(commits):  # oldest first; a step's test commit and code commit join one entry
        m = TRAILER.search(msg)
        files = git(root, "show", "--format=", "--name-only", sha).splitlines()
        if m:
            s = next((x for x in steps if (x["project"], x["num"]) == (m.group(1), m.group(2))), None)
            if s:
                s["sha"] = sha
                s["files"] += [f for f in files if f not in s["files"]]
                s["commits"].append((sha, files))
            else:
                steps.append({"sha": sha, "project": m.group(1), "num": m.group(2), "files": list(files),
                              "commits": [(sha, files)]})
        else:
            other_commits.append((sha, msg.splitlines()[0] if msg else "", files))

    # 1. Steps closed and evidence
    out.append("### 1. Steps closed and their evidence")
    project = steps[0]["project"] if steps else None
    for s in steps:
        build = next((f for f in s["files"] if is_build_file(f) and Path(f).parent.name == s["project"]), None)
        s["build"] = build
        info = parse_step(git(root, "show", f"{oid}:{build}"), s["num"]) if build else None
        s["info"] = info
        if not info:
            out.append(f"- step {s['num']} · commit {s['sha'][:7]} · build file step not found in the commit")
            out.append(f"  {test_first(s['commits'])}")
            continue
        ticked = sum(1 for t, _ in info["boxes"] if t)
        flag = "" if ticked == len(info["boxes"]) else f" · ⚠ {len(info['boxes']) - ticked} box(es) unticked"
        out.append(f"- step {s['num']} — {info['title']} · commit {s['sha'][:7]} · {ticked}/{len(info['boxes'])} ticked{flag}")
        out.append(f"  {info['verified'] or '⚠ no Verified: line'}")
        out.append(f"  {test_first(s['commits'])}")
    if not steps:
        out.append("- none: no commit on this branch carries a Loop-Step: line")
    out.append("")

    # 2. Checks rerun on the PR head
    out.append("### 2. Checks rerun on the PR head")
    wt = Path(root) / ".claude" / "worktrees" / "review-prs"
    if not wt.exists():
        git(root, "worktree", "add", "-q", "--detach", str(wt), oid)
    else:
        git(str(wt), "checkout", "-q", "--detach", oid)
    checks = [(f"step {s['num']} Check:", s["info"]["check"]) for s in steps if s.get("info") and s["info"]["check"]]
    checks += [(Path(c).name, f"python3 {c}") for c in HOOK_CHECKS if (wt / c).exists()]
    if not checks:
        out.append("- no Check: line on any closed step, and no hook check in this repo")
    for label, cmd in checks:
        p = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True, timeout=600)
        tail = (p.stdout.strip() or p.stderr.strip()).splitlines()[-1:] or [""]
        out.append(f"- {label} `{cmd[:120]}` → {'PASS' if p.returncode == 0 else 'FAIL'} exit {p.returncode} · {tail[0][:120]}")
    out.append("")

    # 3. Files outside the step
    out.append("### 3. Files changed outside what the step names")
    outside = []
    for s in steps:
        text = s["info"]["body"] if s.get("info") else ""
        for f in s["files"]:
            if f == s.get("build") or f in text or Path(f).name in text:
                continue
            outside.append(f"- step {s['num']}: {f}")
    for sha, head, files in other_commits:
        outside += [f"- commit {sha[:7]} with no Loop-Step line ({head[:60]}): {f}" for f in files]
    out += outside or ["- none"]
    out.append("")

    # 4-6 from the run logs
    nums = {s["num"] for s in steps}
    logs = run_logs(project, nums) if project else []
    attempts, n8n, hubspot = scan_logs(logs, guard)
    src = f"run logs read: {', '.join(f.name for f in logs)}" if logs else \
        "⚠ no run log on this machine for this PR (cloud run, or the files were moved): items 4–6 unread"
    out.append("### 4. Attempted sends, publishes and deletes")
    out.append(f"- {src}")
    if not guard:
        out.append("- ⚠ .claude/hooks/agent-guard.py not found: nothing to match against")
    out += [f"- {a}" for a in attempts] or (["- none"] if logs else [])
    out.append("")
    out.append("### 5. n8n drafts the run left")
    for action, ids, settings, err, f in n8n:
        note = " · ⚠ settings change: live without a publish" if settings else ""
        out.append(f"- {action} · workflow {', '.join(ids) or '?'}{' · failed' if err else ''}{note} · {f}")
    if logs and not n8n:
        out.append("- none")
    out.append("")
    out.append("### 6. HubSpot records the run wrote")
    out += [f"- {a}{' · failed' if err else ''} · {inp} · {f}" for a, inp, err, f in hubspot] or (["- none"] if logs else [])
    out.append("")
    out.append("### 7. Decision")
    out.append(f"- merge, or reject with a one-line reason: review-prs.py --reject {number} \"<reason>\"")
    return "\n".join(out)


def reject(root, number, reason):
    reason = reason.strip()
    if not reason or "\n" in reason:
        sys.exit("The reason must be one line of text.")
    run(["gh", "pr", "comment", str(number), "--body", REJECT_PREFIX + reason], root)
    state = run(["gh", "pr", "view", str(number), "--json", "state", "-q", ".state"], root).stdout.strip()
    if state == "OPEN":
        run(["gh", "pr", "close", str(number)], root)
    print(f"PR #{number}: reason written{'; closed' if state == 'OPEN' else f'; already {state.lower()}'}")


def main():
    root = git(os.getcwd(), "rev-parse", "--show-toplevel")
    args = sys.argv[1:]
    if args[:1] == ["--reject"]:
        if len(args) != 3:
            sys.exit(__doc__)
        return reject(root, args[1], args[2])
    if any(not a.isdigit() for a in args):
        sys.exit(__doc__)
    nums = args or [str(p["number"]) for p in json.loads(run(
        ["gh", "pr", "list", "--state", "open", "--json", "number,headRefName"], root).stdout)
        if p["headRefName"].startswith(AGENT_HEADS)]
    if not nums:
        print("No open agent PRs.")
        return
    guard = load_guard(root)
    print("\n\n".join(review(root, n, guard) for n in nums))


if __name__ == "__main__":
    main()
