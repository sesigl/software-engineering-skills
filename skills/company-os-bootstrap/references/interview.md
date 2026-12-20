# Interview Question Bank

Disclosed reference for Steps 2 and 3 of [`company-os-bootstrap`](../SKILL.md). Ask at most four grouped
questions per turn. Each question has a recommended default that fits what the exploration found. Ask
only what the repository, the attachments and the conversation do not answer.

## Contents

- Round 1: the minimum to start
- Later rounds: the question bank by group
- Marked defaults and placeholders
- Blueprint format

## Round 1: the minimum to start

These four groups unblock the blueprint. Everything else can start as a marked default.

1. **Company and purpose.** Company or trading name, the owner (the CEO), the legal form and the
   jurisdiction, the purpose in one sentence, and the current validation step (for example "free pilot
   before paid work").
2. **Audience and hard constraints.** Who the users are (for example children aged 3 to 6 and their
   parents), the market, the language of user-facing text and the language of internal documents
   (default: plain technical English, ASD-STE100), and the constraints that no growth goal may break
   (safety, privacy, data that never leaves the device, no advertising).
3. **Products and apps.** Each product, each deployable app with its folder, the stack, and whether the
   code exists already. Default: one app; apps meet only through documented links and parameters.
4. **Modules.** Which modules to add now (the default in brackets):
   weekly roadmap proposal [yes], weekend cleanup run [yes, when code exists], weekend architecture run
   [yes, when code exists], persona feedback loop [yes, when there is a user-facing app], release and
   deploy [yes, when an app deploys], one external agent per role (SEO, marketing, research, other)
   [none], operator guide for the CEO [no], code layer through `agent-first-repo-setup` [yes for a new
   code repository].

## Later rounds: the question bank by group

Ask a group only when a chosen module or the core needs it and the context does not answer it.

**Governance and money**
- Principles: the numbered decision principles. Default: safety first, learning or value before
  engagement, privacy by default, validation before growth.
- Decision rights: the CEO, Claude Code, advisers (lawyer, tax adviser, domain specialist) who own
  controls. Default: the CEO decides everything on the approval floor; Claude decides routine work below
  it inside the epic.
- Approval-floor categories. Default: `scope`, `permissions`, `data-handling`, `cost`, `compliance`,
  `external-commitment`, `durable-decision`.
- Validation before growth. Default: before the validation gate, no new paid provider and no new OS
  capability unless it removes a blocker, a risk or a cost.
- Budget: the monthly cap, and each paid provider with its hard limit or spend alert. Default: no
  paid provider without a limit; the Claude subscription is outside the table.

**Gates, controls and stages**
- Business gates in order. Default: `operations` (now), `pilot-publication`, `public-release`,
  `paid-work`, `company-formation`.
- Controls per gate: the requirement, the owner (the CEO or an adviser), how to satisfy it, the
  evidence location. Default: seed the controls that the constraints imply, all `open`.
- Product stages. Default: `idea`, `build`, `ceo-test`, `pilot`, `release-candidate`, `released`,
  each with its entry gates.

**Users and words**
- Personas: one per user kind, with goals, context, capabilities, constraints and accessibility
  needs. Mark each `unverified` until real user research supports it.
- Outcomes and policies of the product. Default: placeholders.
- Seed glossary terms (3 to 5), with the words to avoid. One glossary per app plus a glossary map when
  there are several apps.

**Work model**
- Work types. Default: bug (a bug note, goes first), polish (an inbox note, shipped in a batch of
  about five), feature (one whole user experience, at least three stories, at most about three days).
- Lifecycle. Default: `backlog`, `intent`, `plan`, `specify`, `clarify`, `implement`, `feedback`
  (persona loop module only), `harden`, `proof`, `retro`, `review`, `done`, `blocked`, `dropped`.
- Roadmap limits. Default: at most 10 open feature epics, Now = 3, Next = the rest.
- Areas for notes. Default: one per app plus `company-os`.

**Runs and pace**
- Time zone, the weekday run start, the weekend run starts, the weekly proposal day and time. Default:
  the CEO's time zone, early morning; the proposal on Monday before the weekday run.
- Slots per run. Default: 4 independent tasks, at most 2 feature epics.
- Review pace. Default: start no task while 8 or more pull requests wait for the CEO.
- End of the run day. Default: 24:00 in the CEO's time zone.

**Agent surfaces**
- Claude Code: cloud sessions, local sessions, or both. Claude.ai project with scheduled routines and
  thread coordination: yes or no.
- The Git host and how a session lists open pull requests and their files. Default: GitHub through
  `gh api`.
- Per external agent: its role, its model and product, its folder, the character limit of its
  instruction field, its paid API key (in its own workspace with a hard monthly limit), what it may
  merge itself, the language of its paste-in text, and the CEO's approval word for public text. Default: the agent merges nothing; Claude
  merges a pull request with the verdict `memory`; every public word needs `ja <id>` (or the CEO's
  word) on the exact card.
- Merge exceptions: which pull requests Claude may merge without the CEO. Default: agent memory pull
  requests with the verdict `memory`, and weekend cleanup or architecture pull requests under the rule
  in `modules.md`; nothing else.
- Where Claude saves external-agent memory and answers. Default: a direct commit to the default branch
  that changes only that agent's folder. This is a durable rights choice: record it in an ADR.

**Quality and release**
- Fast gate and full gate names. Default: `make check` and `make verify`; neither calls a model or an
  external service.
- Runtime of the generated checks. Default: Python 3 standard library, or the stack that the repository
  already uses.
- Release. Default: the session runs the full gate on the default branch after the CEO merges, then
  deploys each changed app; a preview only when the CEO asks.

**Secrets and personal data**
- Secret names for `.env.example` (names only). Where secrets live: the environment of the session, the
  vault of each external agent.
- Personal data that never enters Git, an epic or a model (for example pilot family names, contacts,
  signed agreements, notes about a child) and where it lives instead.

**Operator guide (module)**
- Format and place: a page the CEO opens (for example an artifact or a static HTML file) that the
  sessions keep in step with the repository, with a source-commit stamp.

## Marked defaults and placeholders

A default with real content (a slot count, a gate list, a lifecycle) is an answer: record it with
`"source": "default"` and write it without a marker. A default without content (the vision, the
outcomes, a cost cap the CEO has not set) gets the placeholder marker from the manifest (default
`[[CUSTOMIZE: <what to decide>]]`), and only in files that `company-os.json#placeholderFiles` lists. The
placeholders check lists every open marker. A later session resumes from that list, not from the
transcript. Never mark a safety rule as a placeholder: a missing safety answer blocks the blueprint.

## Blueprint format

Present the blueprint as one message the CEO can scan in two minutes:

1. **Starting point**: new, adopt, resume or extend, and what exists already.
2. **Answers**: one line per decision, with `default` or `CEO` after it.
3. **Core and modules**: the list, with the code-layer hand-over if chosen.
4. **File tree**: the files to create. For an existing repository, every file that changes, with one
   line on the change. Existing files are never replaced as a whole.
5. **Manual steps for the CEO after the bootstrap**: routines to paste, agents to set up, secrets to
   store in which vault.
6. **Open placeholders**: what stays marked.
7. **Delivery**: commit on a local branch only, or also push and open one pull request. Default: push
   and open a pull request when the repository has a remote.

Ask the CEO to confirm or adjust, then end the turn.
