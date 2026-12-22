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

A skill can also have `evals/<skill-name>/benchmark/` when its main promise needs more than single runs, for example many texts or judges. `claude plugin eval` ignores this folder.

The eval dir is the default `evals/` at the plugin root. `claude plugin eval` rejects eval cases inside `skills/`, because `skills/` is a loaded plugin component directory.

`skills/<skill-name>/evals/evals.json` is the portable, harness-neutral source of each scenario (Agent Skills / skill-creator format). Keep the prompts and assertions in `evals.json` and in `evals/<skill-name>/` synchronized.

## Run the Suite

Use the same command for each skill. It sets the tool grants, the judge, the run count, and a cost limit, and it prints a section for `RESULTS.md`:

```bash
./scripts/run-evals.sh write-like-me                        # one skill
./scripts/run-evals.sh all                                  # all skills
./scripts/run-evals.sh teach-me --model <model>             # another model
./scripts/run-evals.sh teach-me --case "quiz*" --runs 1     # other `claude plugin eval` options
```

The script fails with "INVALID RUN" if an agent stopped before its first turn or with an error. `claude plugin eval` alone exits with 0 in that case.

- Cases that need `Bash` need a sandbox backend. On Linux, install `bubblewrap` and `socat`.
- `--scaffold` runs each case's `scaffold.sh`. The script creates a local git repository with a `main` base branch and a `pr-<n>` branch. Without it, the working directory is empty and the agent has no code to review.
- The default ablation runs each case with the plugin and without it (baseline). The report shows the score delta.
- Raw results go to `evals/results/<timestamp>/`. This directory is git-ignored. Record a summary in `RESULTS.md` instead.
- Each case is one turn. To test a later step of a multi-step skill, write the earlier steps into the prompt as context.

### agent-first-repo-setup

The scaffold cases write files and run `make test`, so the script grants `Bash`, `Write`, and `Edit`:

```bash
./scripts/run-evals.sh agent-first-repo-setup
```

The eval sandbox has these limits. The case prompts tell the agent about them in a "sandbox notes" block. `skills/agent-first-repo-setup/evals/evals.json` does not include this block, because it is harness-specific.

- Writes to `.claude/` are blocked for every tool grant. The agent writes the Claude Code context to `claude-context/` instead, and the graders check that directory.
- There is no network access. The single-context `scaffold.sh` prepares `.venv/` with a Homebrew Python 3.13, because the sandbox blocks interpreters under the user's home (for example pyenv). Set `EVAL_PYTHON` to use a different interpreter.
- `/usr/bin/make` and `/usr/bin/git` are Xcode shims that fail in the sandbox. The agent uses `/Library/Developer/CommandLineTools/usr/bin/make` and `.../git`.
- The run remaps `$HOME`, also for `scaffold.sh`.

### teach-me

The cases need no fixture repository. The research case allows `WebSearch` and `WebFetch`. `--allow-tools WebFetch` grants the gated one, so the agent can read official sources when the sandbox has network:

```bash
./scripts/run-evals.sh teach-me
```

Without network, the research grader also passes when the agent says that its knowledge may be out of date and points to the official source. Use the sonnet judge: the default haiku judge gave false failures on the research graders.

### company-os-bootstrap

The interview and adopt cases need no shell beyond `git` and `ls`. The scaffold and extend cases write files and run `make`, so the script grants `Bash`, `Write`, and `Edit`, with a cost limit:

```bash
./scripts/run-evals.sh company-os-bootstrap
```

The scaffold and extend case prompts carry a "sandbox notes" block, as for `agent-first-repo-setup`: no Git remote (commit locally), no `.claude/` writes (no `.claude/skills` link), and no subagents (the agent does the review round itself). `skills/company-os-bootstrap/evals/evals.json` does not include this block.

The extend case's `scaffold.sh` builds a finished core: it copies the shipped scripts from `skills/company-os-bootstrap/scripts/` of this repository and runs `make check` before the first commit. If the core fails, the scaffold stops.

### write-like-me

The scaffold cases use the voice folder of an invented bicycle blogger. The cases test the rules of the skill (ask, keep the facts, invent nothing). They do not show if a text reads as human. The voice benchmark measures that.

#### Voice benchmark

[`write-like-me/benchmark/benchmark.py`](write-like-me/benchmark/benchmark.py) lets the skill write posts that real bloggers wrote before 2020, and then blind judges rate drafts and real posts in one mixed set. It needs the `claude` CLI and `pip install beautifulsoup4`.

```bash
cd evals/write-like-me/benchmark
python3 benchmark.py run --name <name> --model <model> --judge-model <judge>
python3 benchmark.py score --name <name>
```

| Stage | What happens |
| :--- | :--- |
| fetch | Loads the posts in `blogs.json` from the public WordPress API of each blog. Skips a post that was changed after September 2022. |
| notes | An agent turns each real post into flat notes in its own words. All later runs use the same notes. |
| material | An agent deletes about half of the words of the real post. A script then changes the order and adds fillers, so that the rest looks like a dictation of the blogger. |
| voices | The skill learns each voice from ten samples, exactly as it does for a user. |
| drafts | Each arm writes each post in an empty folder that does not hold the real post. From material: `skill-own-words` and `samples-own-words` (same samples, no skill). From flat notes: `skill`, `samples-best-of-3` (three drafts and blind readers, no skill), and `plain` (only a prompt). |
| judges | Each judge rates four drafts and four real posts, and never sees two versions of one post. |
| score | Prints the mean ratings with 95% intervals, the distance to the blogger's habits, and the share of text that is copied from the real post. |

- Cost on 2026-12-22: about 0.40 USD for each draft of the skill, 0.14 USD for each judge, and 2 USD for each draft of `samples-best-of-3`. A run with 18 posts and three new arms took 33 USD. If the cost limit stops a run, the finished drafts stay, and the same command with a higher limit does the rest. For a cheap check, use `--blogs zucchini --posts 1 --arms plain --ratings-per-draft 1`.
- If a run stops, start the same command again. It continues where it stopped. `--max-cost-usd` limits the cost of one call.
- To compare two models as writers, use the same `--judge-model` for both.
- To test a change of the skill, use `--set dev --compare-ref <commit before the change>`. Both versions write with the same voices and are rated in one panel. Record the result under "Compared versions" in `RESULTS.md`.
- Do not trust a difference below about 7 points from one panel. Rate the same drafts in a second run, or use more posts. More posts help more than more ratings.
- To improve the skill, use `--set dev`. Use the `test` set only to report a result. After you change the skill because of a test result, replace the `posts` of the test blogs with posts that no run has used.
- To add a blog, add an entry to `blogs.json`: the API address, ten post IDs as `samples`, and at least two other IDs as `posts`. Use only posts that the blogger wrote without help and before 2020.
- To add an arm, add a prompt to `ARMS`.
- To ask people and not models, run `benchmark.py humans --name <name>`. It writes one folder of texts with a `ratings.csv` for each reader. Then run `benchmark.py score --name <name> --ratings a.csv,b.csv`.
- The blog texts stay in `evals/results/benchmark/`, which is git-ignored. Do not commit or publish them.

## Evaluate a New Model

1. Run `./scripts/run-evals.sh all --model <model>`. For `write-like-me`, also run the voice benchmark (see below).
2. Keep the judge the same as in the recorded run. If you change the judge and the writer together, you cannot tell which one changed the score.
3. Compare the "Without" column with the recorded one. If the new model passes a case without the skill, that part of the skill is possibly not necessary any more.
4. If a score with the skill drops, read the outputs in the HTML report before you change the skill.
5. Record the run in `RESULTS.md`.

## Extend the Suite

- **New case:** add `evals/<skill-name>/<case-name>/` with `case.yaml` and `graders/`. Add the same prompt and assertions to `skills/<skill-name>/evals/evals.json`, and name the case in the "Evals" section of the skill README. `./scripts/validate-skills.sh` checks the README.
- **New skill:** use the skill name as the `tag` of its cases. If the cases need more than read access, add a line to `options_for` in `scripts/run-evals.sh`.
- **A failure in real use:** first write a case that shows it, then change the skill. Do not change a grader and the skill in the same step, because then the scores before and after are not comparable.

## Write Graders

- A grader of `type: llm` sees only the last message by default. Write criteria that the last message can prove.
- Use `type: tool_used` (with `input_match`) to check file reads or tool calls, for example that the agent loaded a `references/` file.
- The `Skill` `tool_used` grader is a plugin-fired indicator. It is not part of the score under ablation.
- The agent has no GitHub remote. Grade what the agent does before an outward action (for example, asking for confirmation), not the action itself.

## Record Results

After a run that changes scores, replace the section of the skill in `RESULTS.md` with the output of `run-evals.sh`, fill in the model, and add the findings. Keep a short history of earlier runs and of what changed between them.
