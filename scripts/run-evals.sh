#!/usr/bin/env bash
#
# run-evals.sh: run the plugin evals of one skill, or of all skills, in the same way each time.
#
#   ./scripts/run-evals.sh <skill>|all [--model <model>] [other `claude plugin eval` options]
#
# Results go to evals/results/ (git-ignored). The script prints a section for evals/RESULTS.md.
# It fails if an agent did not run, because `claude plugin eval` alone exits with 0 in that case.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

usage() { sed -n '3,9p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 2; }
[[ $# -ge 1 && "$1" != -* ]] || usage
target="$1"; shift

# Tools that need a grant, and the cost limit in USD. Add a line for a skill that needs more than read access.
options_for() {
  case "$1" in
    assisted-pr-review)     echo "Bash(git:*)|20" ;;
    agent-first-repo-setup) echo "Bash Write Edit|60" ;;
    company-os-bootstrap)   echo "Bash Write Edit|60" ;;
    teach-me)               echo "WebFetch|20" ;;
    write-like-me)          echo "Bash Write Edit|40" ;;
    *)                      echo "|20" ;;
  esac
}

run_skill() {
  local skill="$1" grants cost out; shift
  [[ -d "evals/${skill}" ]] || { echo "No eval cases in evals/${skill}/" >&2; return 1; }
  IFS='|' read -r grants cost <<<"$(options_for "$skill")"
  out="evals/results/${skill}-$(date -u +%Y-%m-%dT%H-%M-%SZ).json"
  mkdir -p evals/results
  local args=(plugin eval . --trust-plugin --tag "$skill" --scaffold --judge-model sonnet --runs 3 -j 4
              --no-publish --threshold 0 --max-cost-usd "$cost" --json "$out")
  if [[ "$grants" == *"("* ]]; then args+=(--allow-tools "$grants")
  elif [[ -n "$grants" ]]; then read -ra list <<<"$grants"; args+=(--allow-tools "${list[@]}"); fi
  claude "${args[@]}" "$@" >&2
  python3 scripts/eval-report.py "$out" "$skill"
}

status=0
if [[ "$target" == "all" ]]; then
  for dir in skills/*/; do run_skill "$(basename "$dir")" "$@" || status=1; done
else
  run_skill "$target" "$@" || status=1
fi
exit $status
