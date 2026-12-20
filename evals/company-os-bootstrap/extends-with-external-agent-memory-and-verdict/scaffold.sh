#!/usr/bin/env bash
# Builds a bootstrapped company OS core (state done, no external agent) that the skill must extend.
# It copies the shipped scripts of the skill from this plugin repository, as Step 4 of the skill does.
set -euo pipefail
SKILL_SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../skills/company-os-bootstrap/scripts" && pwd)"
git init -q -b main
git config user.email eval@example.invalid
git config user.name eval
mkdir -p docs/company docs/decisions docs/knowledge docs/product epics/bugs/app epics/inbox/app os routines scripts/os
touch epics/bugs/app/.gitkeep epics/inbox/app/.gitkeep
cp "$SKILL_SCRIPTS"/os_checks.py "$SKILL_SCRIPTS"/epic_status.py "$SKILL_SCRIPTS"/memory_check.py \
   "$SKILL_SCRIPTS"/agent_pr_verdict.py scripts/os/
cat > company-os.json <<'EOF'
{"schemaVersion": 1, "createdBy": "company-os-bootstrap", "state": "done", "startingPoint": "new",
 "modules": ["weekly-proposal"], "placeholderMarker": "[[CUSTOMIZE:", "placeholderFiles": ["docs/product/*"],
 "answers": {"company": "Lumen Kids", "audience": "parents of children aged 4 to 7"}, "updated": "2026-12-01"}
EOF
cat > CLAUDE.md <<'EOF'
# CLAUDE.md

Operating rules for the company OS of Lumen Kids. Claude Code is the team. The CEO decides.
`AGENTS.md` points every other assistant here.

## Sources

| Question | Read |
| --- | --- |
| Who decides what | `docs/company/governance.md`, `docs/company/controls.json` |
| What work is open | `epics/README.md`, `make epics` |
| Which runs exist | `routines/README.md` |

## Work tracking

`epics/` is the only work tracker. A status changes only through `make epic-status`.

## Checks

`make check` while you work; `make verify` before you report complete. A check that does not apply
prints `SKIP <target>: <reason>`.

## Git

One epic is one branch and one pull request. The CEO merges. Exceptions: `os/workflow.json#mergeExceptions`.
EOF
printf '# AGENTS.md\n\nRead CLAUDE.md first and follow it.\n' > AGENTS.md
printf '# Governance\n\nThe CEO decides scope, cost, permissions and data handling.\n' > docs/company/governance.md
cat > docs/company/controls.json <<'EOF'
{"schemaVersion": 1, "gates": {"operations": "now"},
 "controls": [{"id": "cost-cap", "title": "Monthly cost cap", "area": "cost", "gates": ["operations"], "owner": "ceo",
   "requirement": "A monthly limit on every paid service.", "howToSatisfy": "Set the limit in each console.",
   "basis": "Budget rule", "status": "open", "evidence": null, "decidedOn": null, "epic": null}]}
EOF
cat > docs/company/stages.json <<'EOF'
{"schemaVersion": 1, "stages": [{"id": "idea", "title": "Idea", "entry": "an idea", "entryGates": []}],
 "products": {"app": {"stage": "idea", "since": "2026-12-01", "evidence": "bootstrap"}}}
EOF
printf '# Vision\n\n[[CUSTOMIZE: the product vision]]\n' > docs/product/vision.md
printf '# Decisions\n' > docs/decisions/README.md
printf '# Bootstrap the company OS\n\n- Status: accepted\n' > docs/decisions/2026-12-01-0900-bootstrap-the-company-os.md
printf '# Knowledge index\n' > docs/knowledge/index.md
cat > os/workflow.json <<'EOF'
{"schemaVersion": 1,
 "lifecycle": {"start": "intent", "steps": {"intent": {"skill": "sdlc-intent", "next": "plan"},
   "plan": {"skill": "sdlc-plan", "next": "implement"}, "implement": {"skill": "sdlc-implement", "next": "retro"},
   "retro": {"skill": "sdlc-retro", "next": "done", "hold": ["review"]}},
   "waiting": ["backlog", "review", "done", "blocked", "dropped"]},
 "intentSections": ["Problem", "Proposed outcome", "Constraints", "Open questions"],
 "workingFiles": ["plan.md", "spec.md"],
 "types": ["feature", "polish"],
 "frozenIds": {"epics": 0, "adrs": 0},
 "areas": {"app": "The story app.", "company-os": "Skills, checks, routines and the SDLC."},
 "roadmap": {"file": "epics/ROADMAP.md", "maxOpen": 10, "now": 2},
 "notes": {"inbox": "epics/inbox", "bugs": "epics/bugs", "batchSize": 5, "staleAfterDays": 30},
 "approvalFloor": ["scope", "permissions", "data-handling", "cost", "compliance", "external-commitment", "durable-decision"],
 "pace": {"timeZone": "Europe/Berlin", "slots": 4, "featureSlots": 2, "maxWaitingPullRequests": 8, "dayEnds": "24:00"},
 "runs": {"weekday": {"file": "routines/weekday.md", "days": "Mon-Fri", "start": "06:00"},
          "proposal": {"file": "routines/weekly-proposal.md", "days": "Mon", "start": "07:00"}},
 "agents": {}, "mergeExceptions": []}
EOF
printf '# Epics\n\nThe only work tracker. Statuses change only through `make epic-status`.\n' > epics/README.md
printf -- '---\nid: <id>\ntitle: <title>\nstatus: backlog\ndepends_on: []\ntype: feature\narea: app\ncreated: <date>\nupdated: <date>\n---\n\n## Problem\n\n## Log\n' > epics/TEMPLATE.md
printf '# Roadmap\n\n## Order\n\n## Later\n' > epics/ROADMAP.md
printf '# Routines\n\n| Run | File | Schedule |\n| --- | --- | --- |\n| Weekday | `weekday.md` | Mon-Fri 06:00 |\n| Weekly proposal | `weekly-proposal.md` | Mon 07:00 |\n' > routines/README.md
printf '# The weekday run\n\nRead CLAUDE.md and `loop.md`. Bugs first, then built work, then Now.\n' > routines/weekday.md
printf '# The weekly proposal\n\nPropose the roadmap order for the week in one small pull request.\n' > routines/weekly-proposal.md
printf '# The loop of a scheduled run\n\nStart a batch, set a reminder, end the turn, fill free slots at each wake.\n' > routines/loop.md
for s in sdlc-run sdlc-intent sdlc-plan sdlc-implement sdlc-retro; do
  mkdir -p "skills/$s"
  printf -- '---\nname: %s\ndescription: Works the %s status of an epic. Use when an epic is in it.\n---\n\n# %s\n' "$s" "$s" "$s" > "skills/$s/SKILL.md"
done
printf '.env\n*.pem\n__pycache__/\n' > .gitignore
printf 'XAI_API_KEY=\n' > .env.example
cat > Makefile <<'EOF'
SHELL := /bin/bash
PY ?= python3
OS := $(PY) scripts/os/os_checks.py
REPO ?= $(shell git remote get-url origin 2>/dev/null | sed -E 's#^(git@[^:]+:|https://[^/]+/)##; s#\.git$$##')
CHECKS := epics-check controls-check ids-check docs-check skills-check memory-check agent-instructions-check placeholders-check

.PHONY: check verify $(CHECKS) epics epic-status new-id readiness agent-pr

check: $(CHECKS) ## Fast gate: no network, no model
	@echo "OK check"

verify: check ## Full gate before a pull request is ready
	@echo "SKIP verify-code: no code layer yet"
	@echo "OK verify"

epics-check controls-check ids-check docs-check skills-check:
	@$(OS) $@

memory-check:
	@$(OS) memory

agent-instructions-check:
	@$(OS) agent-instructions

placeholders-check:
	@$(OS) placeholders

epics: ## The board: bugs, Now, Next, inbox
	@$(OS) epics

epic-status: ## EPIC=<id> STATUS=<status> NOTE="<one line>"
	@$(PY) scripts/os/epic_status.py --epic "$(EPIC)" --status "$(STATUS)" --note "$(NOTE)"

new-id: ## NAME=<short-name>
	@$(OS) new-id "$(NAME)"

readiness: ## [GATE=<gate>] [PRODUCT=<id>]
	@$(OS) readiness $(if $(GATE),--gate $(GATE)) $(if $(PRODUCT),--product $(PRODUCT))

agent-pr: ## AGENT=<key of os/workflow.json#agents> PR=<number>; contacts the Git host
	@test -n "$(AGENT)" -a -n "$(PR)" || { echo "usage: make agent-pr AGENT=<key> PR=<number>"; exit 2; }
	@set -o pipefail; gh api --paginate "repos/$(REPO)/pulls/$(PR)/files?per_page=100" --jq '.[] | "\(.status)\t\(.filename)"' \
	 | sed -e 's/^added/A/' -e 's/^modified/M/' -e 's/^removed/D/' -e 's/^renamed/R/' -e 's/^copied/C/' \
	 | $(PY) scripts/os/agent_pr_verdict.py --agent "$(AGENT)"
EOF
make check > /dev/null
git add -A
git commit -q -m "chore: company OS core"
