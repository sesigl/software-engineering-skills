# Scheduled Runs

Disclosed reference for Steps 4 and 5 of [`company-os-bootstrap`](../SKILL.md). It holds the templates
for `routines/` and the pointer prompts for the scheduled routines of a Claude.ai project.

## Contents

- Verify the product tools first
- `routines/README.md`
- `routines/loop.md`: the shared loop
- `routines/weekday.md`: the weekday run
- Pointer prompts for the scheduled routines

## Verify the product tools first

Product features change faster than training data. Before you write a routine, check your own tool
list and, when you can reach it, the current documentation of the CEO's surface, and use the names they
give. Without either, write the last known form below, rely on the fallback of the loop, and name the
unverified names in the final report:

| Capability the loop needs | Last known form (verify) |
| --- | --- |
| A scheduled routine that starts a session at a time | Claude.ai scheduled tasks in a project, or a cron trigger of Claude Code on the web |
| A reminder that wakes the same session later | `send_later` or a one-shot scheduled task bound to the session |
| One thread per task, started without asking the CEO | A project coordinator (`message_coordinator`, `list_threads`) |
| A list of open pull requests and their files | `gh api repos/<owner>/<repo>/pulls?state=open&per_page=100` and `.../pulls/<n>/files` |

When a capability is missing, write the fallback of the loop (below) into the run file. Write the
verified names into `routines/loop.md` once; the run files refer to it.

## `routines/README.md`

A table with one row per run: the run, its days and start time in the CEO's time zone, its file, what
it does in one line, and what it never does. Add one rule: "The routine prompt in the product holds only
a pointer. Every rule of a run is in this folder, so a change of a run is a pull request. When a
routine prompt holds more than its pointer, the repository wins: report the difference to the CEO."

## `routines/loop.md`: the shared loop

Render this with the answers from `os/workflow.json#pace`.

```markdown
# The loop of a scheduled run

A task is one piece of work in its own thread and pull request: the bug notes of one area, one epic, one
polish batch, one cleanup topic or one architecture candidate. You run the batches and build nothing
yourself, so you stay free to check them.

## Words
- In flight: the open pull requests (draft and ready) with the files each one changes, and the threads
  that work now. The files of an open pull request are out of scope for a new task.
- Busy: a thread works on it now, or its branch got a push in the last 2 hours. Do not take it.
- Stop: the run file of the task names its stop states. A thread that is blocked, failed or done is at
  its stop. A task with no message and no push for 3 hours is silent: report it as unfinished work.
- Main is red: `make verify` fails on the newest default branch. While it is red, start only the task
  that repairs it.

## The loop
A. Start a batch by "One batch" of the run file: at most <slots> independent tasks that change
   disjoint files (at most one polish batch per area). Post which tasks started and which wait, and why.
B. Set a reminder for about one hour later and end the turn. A turn that waits holds the session and
   cannot be woken.
C. At each reminder: fetch the default branch, check each task, and fill each free slot at once by the
   same rules. Do not wait for the other tasks. When a merge on the default branch gives a ready pull
   request a conflict, merge the default branch into it, run `make verify` and update `## Checks`.
   Post a short report of what stopped and what started. Then set the next reminder.
D. Read the time in <time zone> at each wake. Start no new task after <day end>; let the tasks in work
   reach their stop, post the last report and end without a reminder.
E. Pace: count the open pull requests that are not drafts. Start only as many tasks as keep that count
   plus the tasks in work below <maxWaitingPullRequests>. A day without reviews stops the work by itself.

## Fallback without the tools
Without a reminder tool or a thread coordinator, work the tasks of one batch yourself, one after the
other, with the same rules, and start no new task after about six hours.

## Always
- Start the threads once per batch, with one short brief per task. The thread has the repository: do
  not paste skill text into a brief.
- Do not comment on the Git host. Do not call a paid service unless the run file allows it.
```

## `routines/weekday.md`: the weekday run

```markdown
# The weekday run

Starts every weekday at <start> <time zone> with "work on the next epic". Read CLAUDE.md,
skills/sdlc-run/SKILL.md, "The three types of work" in epics/README.md, this file and routines/loop.md.
Claude never merges a pull request of this run, except an agent memory pull request (below).

- The task: one epic, the bug notes of one area, or one polish batch.
- A task is at its stop when its pull request is ready, when its epic status on its branch is `review`,
  `done` or `blocked`, or when it waits for a CEO question.

## Agent mail (takes no slot; only when os/workflow.json#agents is not empty)
For each external agent: answer each request file with `Status: open` by its lead skill, and merge each
open pull request with the agent's title prefix when `make agent-pr` gives `memory` and `make check`
passes on that pull request's head commit. Every other agent pull request waits for the CEO.

## One batch
1. Look at what is in flight. For each open pull request that names an epic, the status on its branch is
   the status of the epic. A branch that names an epic without a pull request means the epic is claimed.
2. Fill up to <slots> tasks in this order: bugs first (one area per task); work that is already built
   (`implement` or later), the latest status first; the feature epics of Now in roadmap order, at most
   <featureSlots> at a time; one polish batch for an area whose inbox holds about <batchSize> notes and
   that no task in work changes; then prepare epics of Next up to `clarify`. Build nothing from Next or
   from `## Later`. Do not take an epic in `blocked` or `review`, or one with an open CEO question; when
   preparing an epic of Next raises a CEO question, that epic stops there and waits.
3. Each task runs `sdlc-run` until its stop. Then tell the CEO in the project chat what moved and what
   waits for the CEO.
```

## Pointer prompts for the scheduled routines

Each routine prompt is three lines. Give them to the CEO in the final report; the CEO pastes them.

```text
Weekday run of <company>. Start: <days> <HH:MM> <time zone>.
Read CLAUDE.md, then follow routines/weekday.md and routines/loop.md in the repository.
The repository wins over this prompt.
```

Write one such prompt per run that the CEO chose (`weekday`, and the module runs in
[`modules.md`](modules.md)), each with the file of that run.
