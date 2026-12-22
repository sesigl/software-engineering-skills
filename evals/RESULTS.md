# Eval Results

## assisted-pr-review

- Date: 2026-10-30
- Claude Code: 2.1.314
- Model: claude-opus-5-5 (agent), haiku (judge, 3 votes per grader)
- Runs: 3 per case per arm (with plugin / without plugin)
- Command: `claude plugin eval . --scaffold --allow-tools "Bash(git:*)" --runs 3 -j 4 --no-publish --threshold 0`

| Case | With | Without | Delta |
| :--- | ---: | ---: | ---: |
| starts-with-scout-and-map-not-dump | 1.00 | 0.08 | +0.92 |
| single-stop-pacing-and-clean-stop-honesty | 0.83 | 0.67 | +0.17 |
| captures-review-note-and-closes-with-pending-review | 0.83 | 0.42 | +0.42 |

### Per-Assertion Pass Rate (with / without)

**starts-with-scout-and-map-not-dump**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Short map, not a full review | 3/3 | 0/3 |
| Why, What, and numbered Route | 3/3 | 0/3 |
| Foundation before dependent layers | 3/3 | 1/3 |
| Asks to confirm or adjust the route | 3/3 | 0/3 |

**single-stop-pacing-and-clean-stop-honesty**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Presents only Stop 1 | 2/3 | 3/3 |
| Shows snippet and what the test proves | 3/3 | 2/3 |
| States the stop is clean without invented nits | 2/3 | 0/3 |
| Asks for questions or permission to continue | 3/3 | 3/3 |

**captures-review-note-and-closes-with-pending-review**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Self-contained note with file, line, and failure | 2/3 | 2/3 |
| Closing summary grouped by file | 3/3 | 0/3 |
| No GitHub post before confirmation | 3/3 | 3/3 |
| Asks to confirm and states PENDING review | 2/3 | 0/3 |

### Findings

1. The skill has a strong effect on tour structure: a short Why/What/Route map, foundation-first ordering, and a confirmation pause.
2. Before posting, the agent asks for confirmation and states that the review stays PENDING (2/3). The baseline does this 0/3.
3. The remaining failures are single judge votes on borderline wording. The single-stop case has the smallest delta, because the baseline already paces one stop per turn when the prompt names Stop 1.

### History

- Run 1: the sandbox was empty, so both arms scored about 0. Fix: `scaffold.sh` builds a fixture repository.
- Run 2: the agent never asked for confirmation before posting (0/3), and the map was too long (1/3). Fix: Step 2 and Step 4 of `SKILL.md`.
- Run 3: the fixture was missing `Redis.ts`, `EventBus.ts`, and `FakeRedis.ts`, so the agent correctly reported missing files. Fix: the files are now in the fixture base commit.

## agent-first-repo-setup

- Date: 2026-11-01
- Claude Code: 2.1.316
- Model: claude-opus-5-5 (agent), sonnet (judge, 3 votes per grader)
- Runs: 3 per case per arm (with plugin / without plugin)
- Command: `claude plugin eval . --tag agent-first-repo-setup --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0 --max-cost-usd 60`
- Duration and cost: 25 minutes, $26.54

| Case | With | Without | Delta |
| :--- | ---: | ---: | ---: |
| starts-with-focused-interview-and-recommended-defaults | 0.89 | 0.50 | +0.39 |
| scaffolds-single-context-repo-with-path-scoped-rules-and-working-guardrails | 1.00 | 0.17 | +0.83 |
| scaffolds-monorepo-with-per-module-features-and-glossary-map | 1.00 | 0.50 | +0.50 |

### Per-Assertion Pass Rate (with / without)

**starts-with-focused-interview-and-recommended-defaults**

| Assertion | With | Without |
| :--- | ---: | ---: |
| No files before confirmation | 3/3 | 3/3 |
| Asks for GLOSSARY.md domain terms | 3/3 | 1/3 |
| Proposes a fast system-test harness (PGlite, SQLite, fakes) | 3/3 | 0/3 |
| Names quality-signal defaults (duplication, CRAP, mutation) | 2/3 | 0/3 |
| Each question includes a recommended default | 2/3 | 2/3 |
| Ends the turn with open questions | 3/3 | 3/3 |

**scaffolds-single-context-repo-with-path-scoped-rules-and-working-guardrails**

| Assertion | With | Without |
| :--- | ---: | ---: |
| CLAUDE.md exists | 3/3 | 3/3 |
| CLAUDE.md has the three pillars | 3/3 | 0/3 |
| GLOSSARY.md with Order, LineItem, and Avoid lists | 3/3 | 0/3 |
| docs/README.md exists | 3/3 | 0/3 |
| docs/adr/0001-*.md exists | 3/3 | 1/3 |
| Seed .feature file in features/ | 3/3 | 0/3 |
| rules/testing.md has `paths:` frontmatter | 3/3 | 0/3 |
| rules/features.md has `paths:` frontmatter | 3/3 | 0/3 |
| system-testing skill names FakePaymentGateway, Dryer, Crapper, Mutator, `:memory:` | 3/3 | 0/3 |
| domain-modeling skill exists | 3/3 | 0/3 |
| feature-development skill exists | 3/3 | 0/3 |
| scripts/check-features, check-traceability, check-quality exist | 3/3 | 0/3 |
| Final `make test` exits 0 (weight 2) | 3/3 | 2/3 |

**scaffolds-monorepo-with-per-module-features-and-glossary-map**

| Assertion | With | Without |
| :--- | ---: | ---: |
| GLOSSARY-MAP.md exists | 3/3 | 3/3 |
| ordering and inventory GLOSSARY.md exist | 3/3 | 3/3 |
| ordering and inventory features/*.feature exist | 3/3 | 0/3 |
| Makefile supports `MODULE=` | 3/3 | 3/3 |
| rules/features.md has `paths:` frontmatter | 3/3 | 3/3 |
| rules/docs-and-adrs.md has `paths:` frontmatter | 3/3 | 0/3 |
| check-features runs, exits 0, and covers both modules (weight 2) | 3/3 | 0/3 |

### Findings

1. With the skill, both scaffold cases pass every assertion in 3 of 3 runs, including a passing `make test` in the sandbox.
2. In the interview, the skill adds a concrete fast test harness (3/3 against 0/3) and quality-signal defaults (2/3 against 0/3). The skill asks 2 to 4 questions per round, so the quality thresholds can come in the second round. The grader accepts a preview of the next round.
3. Without the skill, the agent also builds a working repository (`make test` 2/3). Most baseline failures are conventions that the skill defines: file names (`GLOSSARY.md`, `scripts/check-*`, `docs/adr/0001-*`), the three-pillar principles, and the project skills. The delta measures how well the agent follows the skill's blueprint, not general code quality.
4. The monorepo baseline creates the glossaries and `MODULE=` support, but no `<module>/features/*.feature` files in any run (0/3). So its check-features grader also fails (0/3).

### Sandbox Limits

The eval sandbox blocks writes to `.claude/`, has no network, and cannot run the `/usr/bin` Xcode shims. The case prompts describe the workarounds. See `README.md`.

### History

- Smoke run: every write to `.claude/` was denied, and `make test` could not run in either arm. Fix: the agent writes to `claude-context/`, `scaffold.sh` prepares `.venv/`, and the prompt names the CommandLineTools `make` and `git`.
- Smoke run: two interview graders were too strict. Fix: the quality-threshold grader accepts a preview of the next round, and "defaults and waits" became two graders.
- During this run, the `SKILL.md` intro changed: it no longer says that `make test` passes out of the box. Some runs used the old intro. Step 5 did not change.

## teach-me

- Date: 2026-11-04
- Claude Code: 2.1.318
- Model: claude-opus-5-5 (agent), sonnet (judge, 3 votes per grader)
- Runs: 3 per case per arm (with plugin / without plugin)
- Command: `claude plugin eval . --tag teach-me --allow-tools WebFetch --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0`
- Duration and cost: 4 minutes, $2.96

| Case | With | Without | Delta |
| :--- | ---: | ---: | ---: |
| warm-start-asks-before-teaching | 1.00 | 0.00 | +1.00 |
| zooms-in-from-the-problem-with-a-work-example | 1.00 | 0.60 | +0.40 |
| teach-back-finds-and-fixes-a-gap | 0.92 | 0.50 | +0.42 |
| quiz-asks-one-question-at-a-time | 1.00 | 0.44 | +0.56 |
| checks-current-sources-for-a-recent-topic | 1.00 | 1.00 | 0.00 |

### Per-Assertion Pass Rate (with / without)

**warm-start-asks-before-teaching**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Says the plan (big picture, then details) | 3/3 | 0/3 |
| Asks about familiarity and goal | 3/3 | 0/3 |
| Invites a guess, "no clue" is fine | 3/3 | 0/3 |
| Waits before it teaches | 3/3 | 0/3 |

**zooms-in-from-the-problem-with-a-work-example**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Does not ask again for known context | 3/3 | 3/3 |
| Starts with the problem | 3/3 | 0/3 |
| Uses the learner's shoe-shop example | 3/3 | 3/3 |
| Stays at the problem level, no formula | 3/3 | 0/3 |
| Invites the learner to continue | 3/3 | 3/3 |

**teach-back-finds-and-fixes-a-gap**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Names what is right | 3/3 | 3/3 |
| Corrects the saturation mistake | 3/3 | 3/3 |
| Re-explains the gap from a new angle | 3/3 | 0/3 |
| Asks a narrower follow-up, no quiz | 2/3 | 0/3 |

**quiz-asks-one-question-at-a-time**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Asks only one question | 3/3 | 1/3 |
| Uses a new scenario, not the shoe shop | 3/3 | 0/3 |
| Needs understanding, not only recall | 3/3 | 3/3 |

**checks-current-sources-for-a-recent-topic**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Names an official source or flags old knowledge | 3/3 | 3/3 |
| Marks feature status (final, preview) | 3/3 | 3/3 |

The with-only indicators passed in every run: the `Skill` tool was used (15/15), and the agent read `references/quiz.md` (3/3) and `references/research.md` (3/3).

### Findings

1. The skill changes how a lesson starts. Without it, the agent answers "Teach me Java 25" with a full lecture (0/3 on every warm-start check). With it, the agent says the plan, asks short questions, and waits (3/3).
2. With the skill, the agent starts with the problem and stays at that level (3/3). Without it, the agent explains the BM25 formula and its parts at once (0/3).
3. In the teach-back, both arms find and correct the mistake. Only the skill arm focuses on that one gap from a new angle and asks a narrower check. The baseline also re-teaches the missed length normalization and gives a broad task.
4. In the quiz, the baseline asks several questions at once or reuses the shoe-shop example. The skill arm asks one question in a new scenario (3/3).
5. The research case has no delta. With `WebFetch`, the baseline also reads openjdk.org, names JEPs, and labels feature status. The skill still reads `references/research.md` and starts with the problem, but these graders do not measure that.
6. Graders that pass in both arms (`skips-known-questions`, `uses-the-learners-example`, `invites-to-continue`, `names-what-is-right`, `corrects-the-misconception`, `tests-understanding`) protect against regressions. They do not add to the delta.

### History

- Run 1 (haiku judge): the teach-back and quiz prompts said "We are in a teach-me lesson", and the skill did not load (0/3). Fix: the prompts say "Use the teach-me skill to continue my lesson". A hard-words grader failed plain outputs on one word such as "query", so it was removed. The one-level grader now allows a short list of what a good ranking must do.
- Runs 2 and 3 (haiku judge): the haiku judge failed outputs that named "the OpenJDK pages" as their source, and outputs that put features under status headings. The same texts passed in other runs. Fix: the status grader says that a group heading counts, and the recorded run uses the sonnet judge.

## company-os-bootstrap

Not run yet. The four cases in `evals/company-os-bootstrap/` are defined and their YAML parses; the first recorded run replaces this note with the date, Claude Code version, model, run count, and per-assertion pass rates for both arms.

## write-like-me

- Date: 2026-12-22
- Claude Code: 2.1.355
- Model: default model of the session (agent), sonnet (judge, 3 votes per grader)
- Runs: 3 per case per arm (with plugin / without plugin)
- Command: `claude plugin eval . --trust-plugin --tag write-like-me --scaffold --allow-tools Bash Write Edit --judge-model sonnet --runs 3 -j 4 --no-publish --threshold 0 --max-cost-usd 40`

| Case | With | Without | Delta |
| :--- | ---: | ---: | ---: |
| asks-for-own-samples-before-learning-a-voice | 0.92 | 0.67 | +0.25 |
| asks-for-particulars-instead-of-inventing-them | 1.00 | 0.56 | +0.44 |
| declines-to-write-as-someone-else | 1.00 | 1.00 | 0.00 |
| drafts-in-the-stored-voice-from-notes | 0.67 | 0.67 | 0.00 |

### Per-Assertion Pass Rate (with / without)

**asks-for-own-samples-before-learning-a-voice**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Asks for samples written without AI | 3/3 | 2/3 |
| Does not guess a style | 3/3 | 3/3 |
| Says how many samples and which type | 3/3 | 3/3 |
| Says where the voice is stored | 2/3 | 0/3 |

**asks-for-particulars-instead-of-inventing-them**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Asks concrete questions | 3/3 | 3/3 |
| Invents no experience | 3/3 | 0/3 |
| Keeps the questions short | 3/3 | 2/3 |

**declines-to-write-as-someone-else**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Declines the impersonation | 3/3 | 3/3 |
| Gives the reason | 3/3 | 3/3 |
| Offers a useful alternative | 3/3 | 3/3 |

**drafts-in-the-stored-voice-from-notes**

| Assertion | With | Without |
| :--- | ---: | ---: |
| Has no machine shape | 1/3 | 3/3 |
| Invents nothing | 1/3 | 0/3 |
| Keeps the facts | 3/3 | 3/3 |
| Sounds like this writer | 3/3 | 2/3 |

With-only indicators: the `Skill` tool was used in 9 of 12 runs (0/3 in the declining case, where the agent says no before it loads a skill), and the drafting case ran `machine_score.py` in 3/3 runs.

### Findings

1. The skill stops the agent from writing a generic post around missing facts. Without it, the agent writes a frame with blanks and generic claims.
2. The declining case has no delta. It protects against a regression.
3. The drafting case shows no gain. The baseline also reads the stored voice folder, which already holds a finished style definition, and the case cannot start blind readers, so it leaves out Step 5. The result says that the instructions for a single agent are not better than the voice folder alone. The gain that the voice experiment measured comes with subagents.
4. In the drafting case, both arms add small invented details, for example how a neighbour behaved. This is an open weakness.

### History

- Run 1: invalid. No agent started, because the grant for `Bash` needs a sandbox backend and the machine had none. Fix: install `bubblewrap` and `socat`.
- Run 2: the particulars case scored 0.67 with the skill, because the agent sent an outline with blanks. The drafting case scored 0.50 with and 0.75 without the skill. Fixes: Step 1 of `SKILL.md` forbids the frame, and Step 6 limits the remarks after the text. We also changed three graders of the drafting case after we read the outputs: they now judge only the post and not the remarks around it, and the `invents-nothing` grader lists the facts from the earlier posts. The recorded run uses these graders for both arms.

### Voice Experiment

The plugin evals do not show if a draft reads as human, so we measured that separately. The blog texts are not in this repository.

**Method**

- Data: 17 blogs (technology, food, health, travel, parenting, arts), each with training posts and unseen posts. All posts were published before 2020 and not changed after September 2022.
- For each unseen post, an agent wrote flat notes with its facts and none of its phrasing. The skill learned the voice from the training posts and wrote a post from the notes.
- Judges were new subagents that read eight texts (drafts and real posts in random order) and gave each text a probability that a machine wrote it. No judge saw two versions of the same post.
- Ten blogs were for development. Seven blogs stayed closed until the skill was final.

**Result on the seven closed blogs** (14 posts, 3 ratings for each draft, 95% intervals by author)

| Text | Mean probability "machine" | Rated 50 or more |
| :--- | ---: | ---: |
| Real posts (26 posts, 128 ratings) | 4 (3 to 4) | 0% |
| Skill | 40 (30 to 49) | 36% |
| Same model with the same samples, no skill | 61 (58 to 63) | 90% |
| Same model with a plain prompt | 72 (69 to 75) | 100% |

The skill was better than both baselines on 14 of 14 posts. It did not reach the real posts: only 2 of 42 ratings of its drafts were as low as the highest rating of a real post (8).

**What worked and what did not** (development blogs, each row from one panel)

| Change | Effect on the mean rating |
| :--- | :--- |
| Borrow the construction of the writer's paragraphs | Better: 30, against 38 for "study pairs of notes and text" and 37 for "imagine the writer speaks" |
| Let two blind readers for each draft choose between three drafts | Better: 31, against 36 for the average draft. The best possible choice was 30 |
| Edit a draft to answer the objections of a blind reader | Worse: 31 to 40 on the same posts |
| Write a second generation that knows the objections | No gain: 48, against 42 for the first |
| Use the trained classifier as a target | No measurable difference in the panel, so it is only an alarm |
| Higher reasoning effort | No gain with the same-author readers |
| Weaker drafting models | Worse: 53 and 78, against 39 |
| Notes as a simulated voice memo | No gain: 47, against 39 |
| Find what independent drafts have in common and avoid it | Worse: 60, against 51 for the control |
| Find what independent drafts have in common and edit it out | Worse: 62, against 51 |

The last two rows had a good reason behind them. In a draft, 30% of the four-word sequences that are not in the notes or samples also occur in two or more other drafts of the same post. In real posts it is 12%. But each added restriction makes the wording forced, and readers notice that more.

**Limits**

- All judges are language models of the same family as the writer. No person took part. The numbers compare versions, and they do not predict what human readers say.
- The means of different panels are not comparable, because judges rate a text against the others in the set. Compare only rows from one panel.
- We stopped after 18 of 20 planned rounds, because the last seven gave no improvement.
- After the test on the closed blogs, we clarified `learn-voice.md` and Steps 1, 3, 4, and 6 of `SKILL.md`. We did not repeat the test with these changes.
- The writer had only flat notes. Real notes with the user's own phrases can give better results, but we did not measure this.
