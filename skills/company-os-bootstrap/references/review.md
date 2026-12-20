# Review Loop, Probes and Dry Runs

Disclosed reference for Step 6 of [`company-os-bootstrap`](../SKILL.md).

## Contents

- Reviewer brief
- Rubric
- Stop rule
- Violation probes
- Dry runs

## Reviewer brief

Start a fresh subagent for each round (without a subagent tool, do the round yourself as a separate
pass). Give it the confirmed blueprint, the list of generated files and
the rubric below. Do not give it the interview transcript or your own opinion of the result: a reviewer
that reads your reasoning tends to agree with it. Ask for this output:

```text
VERDICT: PASS or FAIL (PASS only with zero blockers)
BLOCKERS: numbered; each names the file, the rubric item and the concrete fix
IMPROVEMENTS: numbered; each with the concrete fix
```

The same brief, with only the blueprint, serves the optional pre-check before the CEO sees the
blueprint.

## Rubric

A blocker is a failure of items 1 to 6. Items 7 and 8 give improvements.

1. **Traceable answers.** Every blueprint answer appears in the file that owns it, and every open
   decision carries a placeholder marker.
2. **No contradiction.** `CLAUDE.md`, `os/workflow.json`, `epics/README.md`, the run files, each agent
   folder README and each paste-in text agree on: who merges what, write scopes, the approval floor,
   pace limits, and where Claude saves agent memory.
3. **Enforced invariants.** Each invariant maps to a check or is marked "manual" in
   `docs/company/governance.md`: the status command, collision-free ids, one file per note, the
   open-question hold, CEO-only controls and stages, untrusted text, the session as CI, dead paths,
   cost limits, the memory check and the verdict.
4. **No secret, no personal data.** No key, password, e-mail address of a person, phone number or name of
   a user in any file. `.env.example` holds names only.
5. **Paths exist.** Every path in a generated document exists; every lifecycle skill exists. Folders
   that an external agent creates on its first write (`log/`, `weeks/`, `requests/`) are exempt.
6. **Pointers, not copies.** Each routine prompt and each paste-in text points into the repository; no
   rule is stated in two places with different words. A paste-in text must restate its agent's hard
   rules, because the agent reads it first; the agent-instructions check keeps it in step.
7. **Lean.** `CLAUDE.md` is near 120 lines or fewer; generated skills are skeletons; no rule tells the
   model what it does by default.
8. **CEO time.** The final report lists every manual step once, in order, with where to paste what.

## Stop rule

Fix every blocker, then start a new round with a new subagent. Stop when a round returns PASS, or after
three rounds. After three rounds, put each remaining blocker into the final report with your
recommendation, and set the manifest state to `scaffolded` instead of `reviewed`.

## Violation probes

Each probe breaks one invariant in the working tree, runs the gate, confirms that the gate fails with a
clear message, and reverts. Run the probes that apply to the chosen modules:

| Probe | Gate that must fail |
| --- | --- |
| Edit `status:` of an epic by hand to a later status | `make check` (epics-check: status differs from the log) |
| Move an epic to `blocked`, then to a later working status | `make epic-status` refuses |
| Run the status command to a status whose exit rule is not met | `make epic-status` refuses |
| Add an epic to `## Order` that does not exist | `make epics-check` |
| Set a control to `done` without evidence | `make controls-check` |
| Add a `CLAUDE.md` file and a line with a fake key (for example `sk-` followed by 20 letters) to an agent folder | `make memory-check` |
| Pipe `M\t<folder>/config/x.md`, `D\t<folder>/old.md` and `A\t<folder>/CLAUDE.md` into the verdict script | `verdict: ceo` |
| Make a paste-in text longer than its limit, or remove one hard rule | `make agent-instructions-check` |
| Add a link to a missing file in `routines/weekday.md` | `make docs-check` |

Completion criterion: every applicable probe made its gate fail, and `git status --porcelain` is empty
afterwards.

## Dry runs

- Run `make check` and `make verify`; both exit 0, and every `SKIP` names its reason.
- Walk one weekday batch on the seeded roadmap: print which tasks the run would start and why, and build
  nothing.
- For each external agent, pipe a sample memory change (`A\t<folder>/log/<date>.md`) into the verdict
  script and confirm `verdict: memory`.
- Read each pointer prompt and each paste-in text once as the product would see it, and confirm every
  path it names exists on the default branch after the merge.
