# Generated Checks

Disclosed reference for Step 4 of [`company-os-bootstrap`](../SKILL.md). The checks are deterministic,
offline (no network, model, credential or Docker) and in one runtime with no third-party dependency:
Python 3 standard library. A check that does not apply prints `SKIP <target>: <reason>` and exits 0; a
silent pass is a defect. Each failure line names the file and what to fix.

## Contents

- Shipped scripts
- What each check enforces
- Makefile
- Formats the checks read

## Shipped scripts

Copy these four files from the skill's `scripts/` folder to `scripts/os/` unchanged. They are tested
together by `scripts/selftest.sh` in the skill (do not copy the self-test). Adapt only defaults that the
blueprint changed.

| Script | What it does |
| --- | --- |
| [`os_checks.py`](../scripts/os_checks.py) | All checks and boards below, one subcommand each |
| [`epic_status.py`](../scripts/epic_status.py) | The only way a status changes: refuses a move outside the lifecycle or with an unmet exit rule, writes the status and a `## Log` line together |
| [`memory_check.py`](../scripts/memory_check.py) | Checks one agent memory folder |
| [`agent_pr_verdict.py`](../scripts/agent_pr_verdict.py) | Reads `git diff --name-status` lines and prints `verdict: memory` (exit 0) or `verdict: ceo` (exit 3) |

When the CEO's repository already uses another runtime for its checks, port the scripts and run the
skill's self-test logic against the port.

## What each check enforces

| Command (`os_checks.py ...`) | Fails when |
| --- | --- |
| `epics-check` | a folder name is not stamped or frozen-numbered; frontmatter lacks a key; status, type or area is unknown; an epic from `plan` on has an empty intent section; the status differs from the last move in `## Log` (a hand edit), or a log line does not start where the line before ended; `depends_on` names an unknown epic or forms a cycle; `## Order` names an unknown epic, a non-feature epic or a wrong title, or holds more than `roadmap.maxOpen` open epics; a `backlog` feature epic is missing from `## Order`; a note is outside `<bugs or inbox>/<area>/` or is not named `YYYY-MM-DD-<slug>.md` (an empty `.gitkeep` is allowed) |
| `epics` | never; prints bug notes, Now, Next, other open epics and the inbox with stale counts |
| `controls-check` | a control lacks a key, has an unknown status or gate, or is `done` or `not-applicable` without `evidence` and `decidedOn`; a product sits in a stage whose entry-gate controls are open |
| `readiness` | with `--gate G`: a control of G is open; otherwise prints gates and products |
| `placeholders` | prints every open marker; fails on a marker in a tracked or untracked file outside `company-os.json#placeholderFiles` (the manifest and `scripts/os/` are skipped) |
| `ids-check` | a new epic folder or ADR takes a number above `os/workflow.json#frozenIds` |
| `new-id NAME` | prints `YYYY-MM-DD-HHMM-NAME` in UTC; fails when NAME is not kebab-case |
| `docs-check` | a relative Markdown link (tracked or untracked file) in `CLAUDE.md`, `AGENTS.md`, `docs/`, `epics/README.md`, `routines/` or `skills/` points to a missing file (code blocks and links with `<` are skipped); an ADR has a bad name or no `- Status:` line; a knowledge document is missing from `docs/knowledge/index.md` |
| `skills-check` | a skill's `name` differs from its folder or `description` is empty; a lifecycle step names a missing skill; a secret file (`.env`, `*.pem`, `*.key`, `id_rsa*`, `credentials.json`) is tracked |
| `agent-instructions` | per agent: the paste-in text between the `---` lines is longer than `maxChars`, misses a string of `hardRules`, holds a placeholder marker, or does not name the `prPrefix` and the folder; the folder README does not name them |
| `memory` | `memory_check.py` fails for an agent folder: a hidden file (except an empty `.gitkeep`), a symbolic link, a file type outside `ext` and `allowFiles`, a file over `maxKb`, an agent rule file, a key, an e-mail address or a phone number |

## Makefile

Render this and keep every target. Each check has its own target, so a probe can run one check, and `make
check` runs them all. Add the code-layer gates to `verify` when a code layer exists. Recipe lines start
with a tab.

```make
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
```

`make agent-pr` gives the verdict only. Claude merges a `memory` pull request after `make check` passes
on that pull request's head commit, not on the default branch: check out the branch (or its head
commit) first.

## Formats the checks read

- **Open question**: a numbered line under `## Open questions`. It stays open until the line carries
  `Answer:`, `Deferred:` or `Not blocking:` with that capital letter, right after the number or after the
  end of a sentence (`Recommended answer:` does not count), for example `1. Which language? Recommended: German.
  Answer: German (CEO, 2026-12-20).` An open question removes the epic from Now and blocks `done`.
- **Empty section**: write `None.` in an intent section that has nothing; an empty heading fails from
  `plan` on.
- **Log line**: `- YYYY-MM-DD: <old> -> <new>. <note>`, written only by `epic_status.py`. Only lines in
  this form count as moves.
- **Paths**: `os/workflow.json#paths` overrides `docs/company`, `docs/decisions` and
  `docs/knowledge/index.md` when an adopted repository keeps its own folders.
- **Roadmap line**: `1. <epic-id> <title exactly as in epic.md>` under `## Order`.
- **ADR**: file `<YYYY-MM-DD-HHMM-short-name>.md` (older ones keep `NNNN-<title>.md`), with a line
  `- Status: proposed | accepted | amended | superseded`.
- **Frozen ids**: `os/workflow.json#frozenIds` holds the highest number of each numbered sequence that
  existed before the bootstrap (`{"epics": 0, "adrs": 0}` for a new repository). Every new id is stamped.
