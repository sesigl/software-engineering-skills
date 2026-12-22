#!/usr/bin/env python3
"""eval-report.py RESULT.json SKILL: print a `claude plugin eval` result as a section for evals/RESULTS.md."""
import json
import sys
from datetime import date

result, skill = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
cases = result.get("cases", [])
errors = [f"{c['name']} ({arm}, run {i}): {str(r.get('error') or 'the agent made no turn')[:200]}"
          for c in cases for arm, runs in c["arms"].items() for i, r in enumerate(runs, 1)
          if r.get("error") or not r.get("turns")]
mean = lambda c, arm: sum(r["score"] for r in c["arms"][arm]) / len(c["arms"][arm]) if c["arms"].get(arm) else None
fmt = lambda x, sign="": "-" if x is None else f"{x:{sign}.2f}"

print(f"\n## {skill}\n\n- Date: {date.today()}\n- Claude Code: {result.get('claudeVersion')}")
print("- Model: TODO (agent), sonnet (judge, 3 votes per grader)")
print(f"- Runs: {max((len(r) for c in cases for r in c['arms'].values()), default=0)} per case per arm (with plugin / without plugin)")
print(f"- Command: `./scripts/run-evals.sh {skill}`\n\n| Case | With | Without | Delta |\n| :--- | ---: | ---: | ---: |")
for c in cases:
    w, o = mean(c, "with"), mean(c, "without")
    print(f"| {c['name']} | {fmt(w)} | {fmt(o)} | {fmt(None if None in (w, o) else w - o, '+')} |")
print("\n### Per-Assertion Pass Rate (with / without)")
for c in cases:
    rates = {}
    for arm, runs in c["arms"].items():
        for r in runs:
            for g in r.get("graders", []):
                rates.setdefault(g["name"], {}).setdefault(arm, []).append(bool(g.get("passed")))
    print(f"\n**{c['name']}**\n\n| Assertion | With | Without |\n| :--- | ---: | ---: |")
    for name, arms in rates.items():
        cell = lambda arm: f"{sum(arms[arm])}/{len(arms[arm])}" if arm in arms else "-"
        print(f"| {name} | {cell('with')} | {cell('without')} |")
if errors or not cases:
    print("\nINVALID RUN. Do not record these scores:", *(errors or ["no case ran"]), sep="\n- ", file=sys.stderr)
    sys.exit(1)
