---
name: company-os-bootstrap
description: Interviews a single-person company owner (the CEO, who also builds) and bootstraps a company operating system in a Git repository, where Claude Code is the whole team. Creates the governance with an approval floor, budget, business gates and product stages, an epic work tracker with a status command, scheduled routines whose prompts only point into the repository, and memory folders with merge verdicts for external personal agents such as Grok for SEO, marketing or research. Then reviews the result with fresh subagents, violation probes and dry runs. Use when a CEO-builder wants to set up, adopt, resume or extend an agent-run company OS, scheduled Claude routines for delivery, cleanup or architecture, or a repository memory for an external agent.
argument-hint: "[company name or repository path]"
license: MIT
author: Sebastian Sigl <akrillo89@gmail.com>
---

# Company OS Bootstrap

Set up a repository that one CEO runs a company from. Claude Code sessions do the work, scheduled
routines keep the work moving, external agents keep their memory in the repository, and the CEO decides
only what is theirs to decide.

This skill owns the **company layer**: governance, work tracker, routines, agent surfaces and CEO
rituals. The `agent-first-repo-setup` skill owns the **code layer**: specs, guardrails and architecture
contracts. When the CEO wants a code layer, hand over to that skill in Step 5; do not copy its steps.

The skill prepares and the CEO acts. It chooses no product idea, gives no legal or tax advice,
creates no account or paid resource, never handles a secret value, publishes nothing, and sends no
message outside the company: those are the CEO's decisions and commitments.

## Design rules for the generated OS

1. **The repository is the single source of truth.** Routine prompts and external agent instructions
   only point into it, because text outside Git drifts without review. On a difference, the repository wins.
2. **Every invariant has a deterministic check or is marked manual.** A rule that only a prompt states
   is a wish; `make check` makes it hold for every session.
3. **The CEO's attention is the bottleneck.** Questions come one batch at a time with a recommended
   answer, the run stops itself when too many pull requests wait, and every manual step is listed once.
4. **Lean context.** `CLAUDE.md` stays near 120 lines. Facts live in documents, procedures in skills.

## Step 1: Find the starting point

Explore with parallel read-only calls: `git status`, the file tree, any `company-os.json`, `CLAUDE.md`,
`AGENTS.md`, `docs/`, `epics/`, manifests and attached documents. Classify the starting point:

- **New**: no company OS files.
- **Adopt**: an existing repository. Inventory what exists; the bootstrap keeps every file and changes
  only what the blueprint lists.
- **Resume**: `company-os.json` exists with a state before `done`. Read its answers and run
  `python3 scripts/os/os_checks.py placeholders` (or search for the placeholder marker). Treat confirmed answers as settled.
- **Extend**: the state is `done` and the CEO wants a new product, app, module or external agent.

Completion criterion: you can name the starting point, the existing files that matter, and the answers
that the context already gives.

## Step 2: Interview

Read [`references/interview.md`](references/interview.md). Ask at most four grouped questions per turn,
each with a recommended default that fits what Step 1 found, then end the turn and wait. Start with the
round-1 minimum; ask later groups only for the core and the chosen modules. Write no file in this step.
For Resume and Extend, ask only what is open or new.

A CEO answer stays settled for the whole bootstrap unless the CEO reopens it. A deferred answer becomes
a default, marked as a placeholder only when it has no real content (see the reference). A missing
safety answer (personal data, secrets, audience protection) is never deferred: ask it.

Completion criterion: every decision that the core and the chosen modules need has a CEO answer or an
accepted default, including the delivery (commit only, or push and open a pull request).

## Step 3: Blueprint

Present the blueprint in the format of `references/interview.md`. For Adopt, list every existing file
that changes, with one line on the change. Unless this is an Extend with one module, let a fresh
subagent check the blueprint for contradictions first, with the brief in
[`references/review.md`](references/review.md). Ask the CEO to confirm or adjust, then end the turn.

Completion criterion: the CEO confirmed the blueprint.

After the confirmation, run Steps 4 to 7 as one continuous run. End the turn only at the final report,
or when the stop rule in Step 6 sends a finding to the CEO. Do not end a turn between steps with a
progress summary.

## Step 4: Scaffold the core

Read [`references/core-templates.md`](references/core-templates.md) and
[`references/checks.md`](references/checks.md). Work on one branch: the session branch in a cloud
session, else a new `bootstrap/company-os` branch. Write `company-os.json` first with state
`blueprint-confirmed`, then create the core with the confirmed answers. For Extend, create only the
core files that are missing; for Adopt, keep existing paths and record them in
`os/workflow.json#paths`:

1. `CLAUDE.md`, `AGENTS.md`, `.env.example` (names only) and `.gitignore` for secret files and
   `__pycache__/`.
2. `docs/company/` (identity, principles, constraints, governance, `controls.json`, `stages.json`),
   `docs/product/`, the glossary, `docs/decisions/` with the bootstrap ADR, `docs/knowledge/index.md`.
3. `os/workflow.json`, `epics/` (README, template, roadmap, note folders) and the generated skills of
   the status table.
4. `routines/README.md`, `routines/loop.md` and `routines/weekday.md` from
   [`references/run-loop.md`](references/run-loop.md), with the tool names from your own tool list.
5. The checks: copy the four shipped scripts from this skill's `scripts/` folder to `scripts/os/` and
   render the Makefile.

Link only to files that exist at the end of this step; Step 5 adds the rows of the modules. For Adopt,
give each existing epic that is not in `backlog` one log line `- <date>: backlog -> <status>. Adopted.`,
so that `make check` accepts its status.

Completion criterion: `make check` exits 0, every non-applicable check prints `SKIP` with a reason, and
the manifest state is `scaffolded`.

## Step 5: Add the modules

Read [`references/modules.md`](references/modules.md) for the chosen modules and
[`references/external-agents.md`](references/external-agents.md) for each external agent. For each agent,
create its folder, README, config entry, lead skill, paste-in text and setup steps, and add its folder
to the memory check. Hand over to `agent-first-repo-setup` when the CEO chose a code layer. Update
`CLAUDE.md`, `epics/README.md` and `routines/README.md` so that each module is reachable from them.

Commit everything locally on the branch of Step 4, so the probes in Step 6 show in `git status`.

Completion criterion: each chosen module has its files, its routine pointer (if it is a run), its checks,
and its row in the documents that point to it; `make check` exits 0; the work is committed.

## Step 6: Review, probe and dry-run

Follow [`references/review.md`](references/review.md):

1. Review rounds with a fresh subagent per round, against the rubric. Fix every blocker. Stop at PASS or
   after three rounds; remaining blockers go to the CEO in the final report. Without a subagent tool,
   do each round yourself as a separate pass against the rubric, and say so in the report.
2. Violation probes: break each applicable invariant in the working tree, confirm the gate fails,
   revert.
3. Dry runs: `make check` and `make verify`, one weekday batch selection that builds nothing, and one
   sample verdict per external agent.

Commit the fixes. Completion criterion: the last round returned PASS (or three rounds ran), every probe
failed its gate, `git status --porcelain` is empty, and `make verify` exits 0. Set the manifest state to
`reviewed`.

## Step 7: Hand over to the CEO

Set the manifest state to `done` and commit. Push and open one pull request only when the blueprint
says so; never ask in the middle of the run. End with one report:

- What exists now: core, modules, and the checks behind `make check` and `make verify`.
- The manual steps for the CEO, in order: merge the pull request; paste each routine pointer prompt
  (show it) with its schedule; set up each external agent with its setup file; store each secret in the
  named vault; set each paid limit.
- The open placeholders, grouped by file.
- The residual review findings with your recommendation.
- How to start: "work on the next epic", "add an epic for ...", "this is broken: ...".

Completion criterion: the report shows each routine pointer prompt word for word with its schedule,
each setup file path, each vault with the secret names it needs, and each paid limit.
