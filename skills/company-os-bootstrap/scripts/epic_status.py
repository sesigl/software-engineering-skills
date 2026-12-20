#!/usr/bin/env python3
"""Move an epic to a new status. Refuse the move when the epic files show that an exit rule is not met.

Usage: epic_status.py --epic <id> --status <status> --note "<one line>" [--root .]

The status in the frontmatter of epics/<id>/epic.md is the single state of the work. This command is
the only way it changes: it writes the status and a `## Log` line together, and `os_checks.py
epics-check` fails when the two differ, so a hand edit shows. Needs os_checks.py in the same folder.
Python 3 standard library only.
"""

import argparse
import datetime
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from os_checks import config, move_before, now_and_next, open_questions, read_epics, section  # noqa: E402


def allowed_moves(old, body, cfg):
    life = cfg["lifecycle"]
    if old == "blocked":
        back = move_before(body, "blocked")
        return {back, "dropped"} - {None}
    moves = {"blocked", "dropped"}
    if old == "backlog":
        moves.add(life["start"])
    if old in ("review", "done"):
        moves.add("implement")
    if old == "review":
        moves.add("done")
    step = life["steps"].get(old, {})
    moves.update([step.get("next")] + step.get("back", []) + step.get("hold", []))
    return {move for move in moves if move and move != old}


def before_implement(status, cfg):
    """True for backlog and the working statuses before implement; an epic that comes back from review or a
    later status has already left Now and returns to finish its work."""
    life, order, step = cfg["lifecycle"], [], cfg["lifecycle"]["start"]
    while step in life["steps"] and step not in order:
        order.append(step)
        step = life["steps"][step].get("next")
    if status == "backlog":
        return True
    return status in order and "implement" in order and order.index(status) < order.index("implement")


def exit_problems(old, new, epic_id, epic, root, cfg):
    if new in ("blocked", "dropped"):
        return []
    folder, body, problems = epic["folder"], epic["body"], []
    if old == "intent":
        for title in cfg.get("intentSections", []):
            if not section(body, title):
                problems.append(f"'## {title}' is missing or empty (write 'None.' when there is nothing)")
    if new == "implement" and epic["front"].get("type") == "feature" and before_implement(old, cfg):
        now, _ = now_and_next(root, cfg)
        if epic_id not in now:
            problems.append("a feature epic enters implement only from Now of the roadmap (make epics)")
    spec = folder / "spec.md"
    if old == "implement" and spec.exists():
        if re.search(r"^\s*- \[ \] \*\*R-", spec.read_text(encoding="utf-8"), re.MULTILINE):
            problems.append("spec.md has an unchecked requirement (- [ ] **R-...)")
    if old == "proof" and new == "retro" and not section(body, "Proof of work"):
        problems.append("'## Proof of work' is missing or empty")
    if new in ("done", "review"):
        for name in cfg.get("workingFiles", []):
            if (folder / name).exists():
                problems.append(f"the working file {name} still exists; sdlc-retro removes it")
        if not section(body, "Retro"):
            problems.append("'## Retro' is missing or empty")
        unchecked = re.findall(r"^\s*- \[ \].*$", section(body, "Stories") or "", re.MULTILINE)
        questions = open_questions(body)
        if new == "done":
            problems += [f"a story is not checked: {s.strip()}" for s in unchecked]
            problems += [f"an open question waits for the CEO: {q}" for q in questions]
        elif not unchecked and not questions:
            problems.append("review is for left work, but no story is open and no question waits; move to done")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--epic", required=True)
    parser.add_argument("--status", required=True)
    parser.add_argument("--note", required=True)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = pathlib.Path(args.root)
    cfg = config(root)
    epic = read_epics(root).get(args.epic)
    if not epic:
        sys.exit(f"FAIL epic-status: epics/{args.epic}/epic.md does not exist")
    old = epic["front"].get("status", "backlog")
    statuses = set(cfg["lifecycle"]["steps"]) | set(cfg["lifecycle"]["waiting"])
    if args.status not in statuses:
        sys.exit(f"FAIL epic-status: unknown status '{args.status}'")
    if args.status not in allowed_moves(old, epic["body"], cfg):
        sys.exit(f"FAIL epic-status: {old} -> {args.status} is not a move of the lifecycle")
    problems = exit_problems(old, args.status, args.epic, epic, root, cfg)
    if problems:
        print(f"FAIL epic-status: {old} -> {args.status} refused for epic {args.epic}:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)

    epic_file = epic["folder"] / "epic.md"
    text = epic_file.read_text(encoding="utf-8").replace("\r\n", "\n")
    front, body = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL).groups()
    today = datetime.date.today().isoformat()
    front = re.sub(r"^status:.*$", f"status: {args.status}", front, count=1, flags=re.MULTILINE)
    front = re.sub(r"^updated:.*$", f"updated: {today}", front, count=1, flags=re.MULTILINE)
    log_line = f"- {today}: {old} -> {args.status}. {args.note.strip()}"
    log = re.search(r"^## Log\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    if log:
        head, tail = body[: log.end(1)].rstrip("\n"), body[log.end(1):]
        body = head + "\n" + log_line + "\n" + ("\n" + tail if tail else "")
    else:
        body = body.rstrip("\n") + "\n\n## Log\n\n" + log_line + "\n"
    epic_file.write_text(f"---\n{front}\n---\n{body}", encoding="utf-8")
    print(f"OK epic-status: epic {args.epic} {old} -> {args.status}")


if __name__ == "__main__":
    main()
