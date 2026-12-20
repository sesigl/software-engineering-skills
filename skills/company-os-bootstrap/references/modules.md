# Module Templates

Disclosed reference for Step 5 of [`company-os-bootstrap`](../SKILL.md). Add only the modules that the
CEO chose. External agents have their own reference: [`external-agents.md`](external-agents.md).

## Contents

- Code layer hand-over
- Weekly roadmap proposal
- Weekend cleanup run and weekend architecture run
- Persona feedback loop
- Release and deploy
- Operator guide

## Code layer hand-over

When the CEO chose a code layer, load the `agent-first-repo-setup` skill with the confirmed answers
that it asks for (domain terms, system shape, stack, test harness, quality bar, harnesses) and tell it
that the blueprint is approved, so it skips its own interview. Merge its outputs into this OS: its
`make check` and `make test` targets become part of the fast and the full gate, its glossary is the
glossary of the app, and its rules stay path-scoped. Keep one `CLAUDE.md`: move its project section
into this OS's `CLAUDE.md` under a short `## Code` heading and keep the total near 120 lines.

Completion criterion: `make verify` runs the code-layer gates, and only one rule file exists.

## Weekly roadmap proposal

Run file `routines/weekly-proposal.md`, with a `runs` entry and a pointer prompt (day and time from the
interview). It is one task, so it does not use `routines/loop.md`. A scheduled session posts one
proposal in the project chat each week and changes no product file. The proposal holds: the bugs fixed and open; the inbox of each area; the stale
notes it deletes (inbox notes seen once and older than `notes.staleAfterDays`; a bug note never gets
stale); the roadmap order it recommends, with one reason per epic; the `## Later` lines it would order;
the questions that wait for the CEO; and the open controls of each product's next stage from
`make readiness PRODUCT=<id>`. The same session deletes the stale notes in one small pull request. The CEO answers in one message;
Claude writes the roadmap in a small pull request of its own.

## Weekend cleanup run and weekend architecture run

Run files `routines/cleanup.md` and `routines/architecture.md`, each with a `runs` entry, a pointer
prompt and a generated skill (`cleanup-run`, `architecture-run`). Both follow `routines/loop.md`.

- Cleanup: first repair its own open cleanup pull requests; then open up to <slots> pull requests, one
  per topic (implementation code or test code), skipping the files of every open pull request.
- Architecture: rate candidates that make the code easier to change, understand and test, and build
  only `Strong` candidates with disjoint files, one pull request each.
- Both may open no pull request when the code is healthy.
- Each pull request gets a retro: how the smell was made, and the best long-term prevention ("nothing"
  is a valid answer).
- Claude merges such a pull request itself only when all of these are true: users see no change, the
  change is off the approval floor and touches no stored data and no gate, `make verify` passes on the
  head commit, and a fresh subagent that gets only the diff and the goal reviews it clean. Otherwise it
  waits for the CEO. Add this rule to `os/workflow.json#mergeExceptions`, for example
  `{"id": "weekend-safe", "what": "cleanup and architecture pull requests", "rule": "no visible change,
  off the approval floor, no stored data or gate touched, make verify passes, fresh review clean",
  "decision": "<bootstrap ADR>"}`.

## Persona feedback loop

Add `feedback` between `implement` and `harden` in `os/workflow.json`, a `sdlc-feedback` skill and
`os/personas.json` (one persona per user kind, each with `id`, `goals`, `context`, `capabilities`,
`constraints`, `accessibilityNeeds`, `riskWeight`, `groundedIn`, `status: unverified` until research
supports it).

The skill: one fresh subagent plays one household (one persona of each kind, rotated by risk weight
across rounds) and uses the whole product as a user. It gets the persona, the user problem, the intended
outcome, safe access steps and the questions. It never gets the solution, the code, the tests or earlier
findings. The main agent classifies each finding (category, severity, confidence, evidence, disposition)
and builds, rejects with evidence, or asks the CEO. Rejected findings keep their evidence. The loop ends
by a convergence rule (for example: no blocker or major finding open, or two quiet rounds in a row) and
a round limit (for example 10); after the limit the open findings go into the epic for the CEO. It does
not wait for the CEO.

## Release and deploy

A merge alone deploys nothing. After the CEO merges, the session fetches the default branch, runs
`make verify`, and when it passes runs `make deploy APP=<app> BRANCH=<default>` for each app that the
pull request changed, then reports the production addresses. When `make verify` fails, it deploys
nothing and reports the failure first. A preview (`make deploy APP=<app> BRANCH=<branch>`) runs only
when the CEO asks. The deploy credentials come from the environment. Write the rule into `CLAUDE.md`
under `## Git` in two lines and the steps into a `release` skill.

## Operator guide

One page for the CEO that explains the OS: the epics workflow, the commands, the gates, setup, the
secret names, safety and cost rules, and the glossary. It records the commit it is synced to (a
`source-commit` stamp). Add a rule to `CLAUDE.md` under `## Keep documentation current`: "When a change
affects what the operator guide describes, update it from `git log <source-commit>..HEAD` and set the
stamp to the new head."
