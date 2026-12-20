#!/usr/bin/env python3
"""Give the merge verdict for a pull request of an external agent: `memory` or `ceo`.

Usage:
  git diff --name-status origin/main...<branch> | agent_pr_verdict.py --agent seo [--config os/workflow.json]
  git diff --name-status origin/main...<branch> | agent_pr_verdict.py --folder seo --rules seo/config/ seo/README.md

The verdict is `memory` only when every change adds or modifies a plain memory file inside the agent's
folder. A rule or setting path, a deleted, moved or copied file, a file outside the folder, a hidden path,
an agent rule file (CLAUDE.md, AGENTS.md, SKILL.md, GEMINI.md) or a file type outside the allow-list makes
it `ceo`: the CEO reviews and merges. Claude merges a `memory` pull request
only after the fast gate passes. Exit code: 0 for `memory`, 3 for `ceo`. Python 3 standard library only.
"""

import argparse
import json
import pathlib
import sys

RULE_FILES = {"claude.md", "claude.local.md", "agents.md", "skill.md", "gemini.md", ".cursorrules"}


def ceo(reasons):
    print("verdict: ceo")
    for reason in reasons:
        print(f"  - {reason}")
    sys.exit(3)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--agent", help="a key of os/workflow.json#agents; sets folder, rules and ext")
    parser.add_argument("--config", default="os/workflow.json")
    parser.add_argument("--folder", help="the agent's memory folder, for example seo")
    parser.add_argument("--rules", nargs="*", default=[], help="rule paths; a trailing / means a folder")
    parser.add_argument("--ext", nargs="+", default=[".md", ".csv"])
    args = parser.parse_args()
    if args.agent:
        try:
            agent = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))["agents"][args.agent]
        except (OSError, KeyError, ValueError) as error:
            ceo([f"cannot read agent '{args.agent}' from {args.config}: {error}"])
        args.folder = agent["folder"]
        args.rules = agent.get("rules", [])
        args.ext = agent.get("ext", args.ext)
    if not args.folder:
        parser.error("give --agent or --folder")

    folder = args.folder.rstrip("/") + "/"
    reasons, count = [], 0
    for raw in sys.stdin:
        fields = raw.rstrip("\n").split("\t")
        if len(fields) < 2:
            continue
        count += 1
        kind, path = fields[0][:1], fields[-1]
        if kind not in ("A", "M"):
            reasons.append(f"{path}: change type {fields[0]} (a deleted, moved or copied file)")
        if not path.startswith(folder):
            reasons.append(f"{path}: outside {folder}")
        parts = path.split("/")
        if any(part.startswith(".") for part in parts):
            reasons.append(f"{path}: hidden path")
        if parts[-1].lower() in RULE_FILES:
            reasons.append(f"{path}: agent rule file; agents must not load instructions from memory")
        low = path.lower()
        if any(low == r.lower() or (r.endswith("/") and low.startswith(r.lower())) for r in args.rules):
            reasons.append(f"{path}: a rule or setting, not memory")
        if not any(path.lower().endswith(ext) for ext in args.ext):
            reasons.append(f"{path}: file type outside {' '.join(args.ext)}")
    if count == 0:
        reasons.append("the pull request changes no file")
    if reasons:
        ceo(reasons)
    print(f"verdict: memory ({count} files)")


if __name__ == "__main__":
    main()
