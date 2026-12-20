# company-os-bootstrap

Interviews a single-person company owner (the CEO, who also builds) and bootstraps a company operating
system in a Git repository. Claude Code is the whole team. Scheduled Claude routines keep the work
moving. External personal agents (for example Grok for SEO, marketing or research) keep their memory in
the repository. The skill then reviews its own result with fresh subagents, violation probes and dry
runs before the CEO relies on it.

## Why

A one-person company that runs on agents fails in quiet ways. A rule that is only in a prompt drifts.
A routine prompt in a product UI changes without review. An external agent writes a planted instruction
into its memory, and the next session follows it. Ten pull requests wait for the CEO while the agents
start more work. A status moves to `done` while a story is open. A model asked to "set up a company OS"
writes many documents, but it does not build the mechanisms that stop these failures.

This skill comes from a working company OS of a sole proprietor: one human, Claude Code sessions,
scheduled routines in a Claude.ai project, and three Grok agents. It keeps the parts that made that OS
hold up, in a generic form:

- The repository is the single source of truth. Routine prompts and agent instructions are pointers.
- Every invariant has a deterministic check: a status command with exit rules, collision-free ids, a
  memory check against prompt injection, and a merge verdict for agent pull requests.
- The CEO's attention is the bottleneck. Questions come in batches with a recommended answer, and runs
  stop when too many pull requests wait for a review.

## How It Works

```text
Step 1: Find the starting point   New, Adopt (keep every file), Resume (from company-os.json and its
        │                         placeholders) or Extend (a new product, module or agent).
        ▼
Step 2: Interview                 At most 4 grouped questions per turn, each with a default
        │                         (references/interview.md). A deferred answer becomes a placeholder;
        │                         a safety answer is never deferred. No file is written.
        ▼
Step 3: Blueprint                 Answers, core and modules, file tree, changes to existing files,
        │                         manual steps for the CEO. The CEO confirms.
        ▼  (one continuous run from here)
Step 4: Scaffold the core         CLAUDE.md (about 120 lines), company documents with controls and
        │                         stages, os/workflow.json, epics/, generated skills, routines/, checks
        │                         (references/core-templates.md, run-loop.md, checks.md, scripts/).
        ▼
Step 5: Add the modules           Weekly proposal, weekend cleanup and architecture runs, persona loop,
        │                         release and deploy, operator guide, external agents
        │                         (references/modules.md, external-agents.md). A code layer is handed
        │                         to agent-first-repo-setup.
        ▼
Step 6: Review, probe, dry-run    Fresh-subagent rounds against a rubric (stop at PASS or after 3),
        │                         violation probes that must make each gate fail, dry runs that build
        │                         nothing (references/review.md).
        ▼
Step 7: Hand over                 One report: what exists, the manual steps in order (routine pointer
                                  prompts, agent setup, vaults, limits), open placeholders, residual
                                  findings.
```

The skill ships four scripts in `scripts/` (Python 3 standard library) that the bootstrap copies into the
CEO's repository unchanged, so every company OS gets the same tested checks:

- `os_checks.py`: the work-tracker, controls, placeholder, id, docs, skills, paste-in and memory checks,
  the board with Now and Next, `readiness` and `new-id`.
- `epic_status.py`: the only way a status changes; it refuses a move with an unmet exit rule, a
  feature epic outside Now, and a jump out of `blocked`, and it writes the status and the log line together
  so that a hand edit fails `make check`.
- `memory_check.py`: an agent memory folder holds no rule file, hidden file, secret or personal data.
- `agent_pr_verdict.py`: an agent pull request is `memory` (Claude merges it after `make check` on its
  head commit) or `ceo` (it waits for the CEO).

`scripts/selftest.sh` builds a fixture company OS in a temporary folder and runs 71 checks against the
scripts, including the violation probes. Run it after every change to a script: `bash scripts/selftest.sh`.

### Boundary with `agent-first-repo-setup`

This skill owns the company layer: governance, work tracker, routines, agent surfaces and CEO rituals.
[`agent-first-repo-setup`](../agent-first-repo-setup/) owns the code layer: Gherkin specs, guardrails
and architecture contracts. When the CEO wants a code layer, this skill hands the confirmed answers to
that skill instead of copying its steps.

## Example Prompts

```text
/company-os-bootstrap
```

```text
I run a one-person company that builds a learning app for children. Set up a company OS in this repo:
Claude Code does the work, scheduled routines run every weekday and on weekends, and a Grok agent does SEO.
```

```text
Add a Grok marketing agent to my company OS. It may only write to marketing/, and every public post
needs my approval.
```

## Evals

Each case runs with and without the plugin. Each case is one turn: later steps put the earlier answers
into the prompt. The cases are in [`evals/company-os-bootstrap/`](../../evals/company-os-bootstrap/),
and the portable copy is in [`evals/evals.json`](evals/evals.json).

| Case | What it checks |
| :--- | :--- |
| `starts-with-grouped-interview-and-writes-nothing` | For a children's app, asks at most four grouped questions with defaults, asks about child safety and personal data, offers the scheduled runs and the SEO agent as modules, and writes no file. |
| `adopts-existing-repo-and-lists-changes-in-blueprint` | In an existing repository, keeps the existing `CLAUDE.md` rules, maps the `TODO.md` items to a bug note, an inbox note and a feature epic, lists the manual steps, and writes nothing before the confirmation. |
| `scaffolds-core-and-gates-pass` | With an approved blueprint, creates the core files and the weekly proposal run, keeps `CLAUDE.md` lean, runs a violation probe, gets `make verify` to exit 0, and ends with routine pointer prompts. |
| `extends-with-external-agent-memory-and-verdict` | Adds a Grok SEO agent: folder rules, config entry, memory check and verdict script in `make check`, a paste-in text, probes that a planted `CLAUDE.md` and a config change are caught, and a report that tells the CEO to use the agent's vault. |

The scores are in [`evals/RESULTS.md`](../../evals/RESULTS.md#company-os-bootstrap).
