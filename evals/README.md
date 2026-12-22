# Plugin Evals

This directory holds the behavioral eval suite for `claude plugin eval`. Each skill has one folder. Each case has its own folder:

```text
evals/
└── <skill-name>/
    └── <case-name>/
        ├── case.yaml          # Prompt, tools, run count, scaffold script
        ├── scaffold.sh        # Builds the fixture repository in the agent's working directory
        └── graders/*.md       # One grader per assertion (llm or tool_used)
```

The eval dir is the default `evals/` at the plugin root. `claude plugin eval` rejects eval cases inside `skills/`, because `skills/` is a loaded plugin component directory.

`skills/<skill-name>/evals/evals.json` is the portable, harness-neutral source of each scenario (Agent Skills / skill-creator format). Keep the prompts and assertions in `evals.json` and in `evals/<skill-name>/` synchronized.

## Run the Suite

```bash
claude plugin eval . --scaffold --allow-tools "Bash(git:*)" --runs 3 -j 4 --no-publish --threshold 0
```

- `--scaffold` runs each case's `scaffold.sh`. The script creates a local git repository with a `main` base branch and a `pr-<n>` branch. Without it, the working directory is empty and the agent has no code to review.
- The default ablation runs each case with the plugin and without it (baseline). The report shows the score delta.
- Raw results go to `evals/results/<timestamp>/`. This directory is git-ignored. Record a summary in `RESULTS.md` instead.
- Each case is one turn. To test a later step of a multi-step skill, write the earlier steps into the prompt as context.

### agent-first-repo-setup

The scaffold cases write files and run `make test`, so they need broader tool grants:

```bash
claude plugin eval . --tag agent-first-repo-setup --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0 --max-cost-usd 60
```

The eval sandbox has these limits. The case prompts tell the agent about them in a "sandbox notes" block. `skills/agent-first-repo-setup/evals/evals.json` does not include this block, because it is harness-specific.

- Writes to `.claude/` are blocked for every tool grant. The agent writes the Claude Code context to `claude-context/` instead, and the graders check that directory.
- There is no network access. The single-context `scaffold.sh` prepares `.venv/` with a Homebrew Python 3.13, because the sandbox blocks interpreters under the user's home (for example pyenv). Set `EVAL_PYTHON` to use a different interpreter.
- `/usr/bin/make` and `/usr/bin/git` are Xcode shims that fail in the sandbox. The agent uses `/Library/Developer/CommandLineTools/usr/bin/make` and `.../git`.
- The run remaps `$HOME`, also for `scaffold.sh`.

### teach-me

The cases need no fixture repository. The research case allows `WebSearch` and `WebFetch`. `--allow-tools WebFetch` grants the gated one, so the agent can read official sources when the sandbox has network:

```bash
claude plugin eval . --tag teach-me --allow-tools WebFetch --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0
```

Without network, the research grader also passes when the agent says that its knowledge may be out of date and points to the official source. Use the sonnet judge: the default haiku judge gave false failures on the research graders.

### company-os-bootstrap

The interview and adopt cases need no shell beyond `git` and `ls`. The scaffold and extend cases write files and run `make`, so they need broader tool grants and a cost cap:

```bash
claude plugin eval . --tag company-os-bootstrap --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0 --max-cost-usd 60
```

The scaffold and extend case prompts carry a "sandbox notes" block, as for `agent-first-repo-setup`: no Git remote (commit locally), no `.claude/` writes (no `.claude/skills` link), and no subagents (the agent does the review round itself). `skills/company-os-bootstrap/evals/evals.json` does not include this block.

The extend case's `scaffold.sh` builds a finished core: it copies the shipped scripts from `skills/company-os-bootstrap/scripts/` of this repository and runs `make check` before the first commit. If the core fails, the scaffold stops.

### write-like-me

The cases need a sandbox backend for `Bash` (on Linux: `bubblewrap` and `socat`). Without it, each run stops with 0 turns and an error, but the suite still ends with exit code 0, so check the turn counts:

```bash
claude plugin eval . --trust-plugin --tag write-like-me --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0 --max-cost-usd 40
```

The drafting case's `scaffold.sh` builds the voice folder of an invented bicycle blogger and a file with notes. The case cannot start subagents, so the agent reads its drafts itself in place of the blind readers.

## Write Graders

- A grader of `type: llm` sees only the last message by default. Write criteria that the last message can prove.
- Use `type: tool_used` (with `input_match`) to check file reads or tool calls, for example that the agent loaded a `references/` file.
- The `Skill` `tool_used` grader is a plugin-fired indicator. It is not part of the score under ablation.
- The agent has no GitHub remote. Grade what the agent does before an outward action (for example, asking for confirmation), not the action itself.

## Record Results

After a run that changes scores, update `RESULTS.md` with the date, Claude Code version, model, run count, and per-assertion pass rates for both arms.
