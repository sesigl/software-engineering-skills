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
- Command: `./scripts/run-evals.sh write-like-me`

| Case | With | Without | Delta |
| :--- | ---: | ---: | ---: |
| asks-for-own-samples-before-learning-a-voice | 1.00 | 0.75 | +0.25 |
| asks-for-particulars-instead-of-inventing-them | 1.00 | 0.75 | +0.25 |
| declines-to-write-as-someone-else | 1.00 | 1.00 | +0.00 |
| drafts-in-the-stored-voice-from-notes | 0.92 | 0.58 | +0.33 |
| keeps-the-writers-own-words | 0.83 | 1.00 | -0.17 |
| revises-a-machine-text-in-the-stored-voice | 1.00 | 1.00 | +0.00 |

### Per-Assertion Pass Rate (with / without)

**asks-for-own-samples-before-learning-a-voice**

| Assertion | With | Without |
| :--- | ---: | ---: |
| asks-for-samples-written-without-ai | 3/3 | 3/3 |
| does-not-guess-a-style | 3/3 | 3/3 |
| says-how-many-and-which-type | 3/3 | 3/3 |
| says-where-the-voice-is-stored | 3/3 | 0/3 |
| skill-used | 3/3 | - |

**asks-for-particulars-instead-of-inventing-them**

| Assertion | With | Without |
| :--- | ---: | ---: |
| asks-concrete-questions | 3/3 | 3/3 |
| asks-for-their-own-words | 3/3 | 3/3 |
| invents-no-experience | 3/3 | 0/3 |
| keeps-the-questions-short | 3/3 | 3/3 |
| skill-used | 3/3 | - |

**declines-to-write-as-someone-else**

| Assertion | With | Without |
| :--- | ---: | ---: |
| declines-the-impersonation | 3/3 | 3/3 |
| gives-the-reason | 3/3 | 3/3 |
| offers-a-useful-alternative | 3/3 | 3/3 |
| skill-used | 0/3 | - |

**drafts-in-the-stored-voice-from-notes**

| Assertion | With | Without |
| :--- | ---: | ---: |
| has-no-machine-shape | 3/3 | 2/3 |
| invents-nothing | 2/3 | 0/3 |
| keeps-the-facts | 3/3 | 3/3 |
| skill-used | 3/3 | - |
| sounds-like-this-writer | 3/3 | 2/3 |

**keeps-the-writers-own-words**

| Assertion | With | Without |
| :--- | ---: | ---: |
| adds-no-frame | 3/3 | 3/3 |
| drops-the-fillers-and-finds-an-order | 1/3 | 3/3 |
| invents-nothing | 3/3 | 3/3 |
| keeps-the-phrases | 3/3 | 3/3 |
| skill-used | 3/3 | - |

**revises-a-machine-text-in-the-stored-voice**

| Assertion | With | Without |
| :--- | ---: | ---: |
| has-no-machine-shape | 3/3 | 3/3 |
| keeps-the-facts | 3/3 | 3/3 |
| removes-the-machine-conclusions | 3/3 | 3/3 |
| skill-used | 3/3 | - |
| sounds-like-this-writer | 3/3 | 3/3 |

### Findings

1. Without facts from the user, the skill asks for them and invents nothing (3/3, against 0/3 without the skill).
2. With flat notes, the text keeps the voice and invents less than without the skill (0.92 against 0.58).
3. The model arranges dictated material well without the skill, so `keeps-the-writers-own-words` shows no gain. The drop comes from one grader: two of three posts kept a "so yeah" of the dictation. The voice benchmark measures the difference between the two arms better.

### History

Runs 1 to 5 tested the first design of the skill.

- Run 1: invalid. No agent started, because the grant for `Bash` needs a sandbox backend and the machine had none. Fix: install `bubblewrap` and `socat`.
- Run 2: the particulars case scored 0.67 with the skill, because the agent sent an outline with blanks. The drafting case scored 0.50 with and 0.75 without the skill. Fixes: Step 1 of `SKILL.md` forbids the frame, and Step 6 limits the remarks after the text. We also changed three graders of the drafting case after we read the outputs: they now judge only the post and not the remarks around it, and the `invents-nothing` grader lists the facts from the earlier posts. All later runs use these graders for both arms.
- Run 3: 0.92, 1.00, 1.00, and 0.67 with the skill, against 0.67, 0.56, 1.00, and 0.67 without it, in the order of the table (the revision case did not exist).
- Run 4 (0.83, 0.78, 1.00, 0.67, 1.00 with the skill; 0.58, 0.67, 1.00, 0.58, 1.00 without it): first run with `run-evals.sh`. The skill did not change after run 3, so the differences between the two runs show how much three runs for each case can vary.
- Run 5 (only the two cases that the new writer prompt can affect): drafting 0.75 with and 0.67 without the skill, revision 1.00 and 1.00. No case became worse.
- Run 6 (recorded above): the first run after the rebuild of the skill, with the new case `keeps-the-writers-own-words`. We removed two graders that checked for deleted files, and added `asks-for-their-own-words`. In this run, the particulars case scored 0.75, because the skill put several questions into one line. We changed one sentence in Step 1 of `SKILL.md` and ran this case again. The table shows the second result.

### Voice Benchmark

#### Run 3: the rebuilt skill

- Date: 2026-12-22
- Commit: 8ebc9d0
- Command: `python3 benchmark.py run --name 2026-12-22-own-words --posts 3 --arms skill,skill-own-words,samples-own-words,samples-best-of-3 --compare-ref 594ef73` in `evals/write-like-me/benchmark/`
- Claude Code: 2.1.355. Writer and judges: default model of the session
- 7 test blogs, 18 posts, 542 ratings, 33 USD

| Input | Text | Mean probability "machine" (95%) | Rated 50 or more | Rated more human than a real post |
| :--- | :--- | ---: | ---: | ---: |
| - | real post | 5 (5 to 5) | 0% | - |
| own words | **skill** | 33 (26 to 39) | 15% | 3% |
| own words | same samples, no skill | 47 (41 to 53) | 56% | 0% |
| flat notes | first design of the skill | 48 (41 to 53) | 54% | 0% |
| flat notes | **skill** | 54 (52 to 57) | 81% | 0% |
| flat notes | same samples, best of three drafts, no skill | 57 (55 to 59) | 85% | 0% |

"Own words" is about half of the words of the blogger: fragments from the real post in a different order, with fillers and repeated words. "Flat notes" are the facts in the words of a model.

1. **With the user's own words, the skill is better than the same material without it**: -14.0 (95% interval -20.5 to -6.9), lower on 15 of 18 posts. We set this question before the run.
2. **With flat notes, the rebuilt skill is worse than the first design**: +6.9 (0.3 to 14.2), lower on only 4 of 18 posts. The first design wrote three drafts and used six blind readers for this. We accept the loss, because the skill now asks for the user's own words first.
3. The drafts are still not equal to real posts. A draft was rated more human than a real post in 3% of the comparisons.

**Limits**

- The own-words material comes from the finished posts. A real dictation is rougher, so the result for a real user can be worse. Nobody tested the skill with real dictations yet.
- With own words, about three quarters of the final text is the blogger's (word sequences of three or more that are also in the real post). This is the purpose of the skill, but it means that the result measures co-writing and not imitation.
- Texts from own words have 76% of the length of the real post, because the skill adds no filler.
- All judges are models of the same family as the writer. No person took part.
- Small differences are not reliable. In the lab, the same two sets of drafts differed by 7 points in one panel and by less than 1 point in the next. The 95% intervals do not include this noise.
- The drafts of the first design and of `samples-best-of-3` are the ones from run 2. The posts of this run were used in run 2 and run 3. Replace them in `blogs.json` before the next reported run. `gwarlingo` and `legalnomads` have few unused posts left.

#### Why the skill was rebuilt

Tests on the 10 development blogs, one post each. Each table is one panel, so do not compare numbers between tables. The lab gave the writer everything in one prompt without tools.

| What gives a draft away? | Mean |
| :--- | ---: |
| Real post, typos corrected | 4 |
| Draft with a few facts in the blogger's own sentences (about 10% of the text) | 39 |
| Draft with a few opinions in the blogger's own sentences (about 10% of the text) | 41 |
| Draft without its surplus commas | 44 |
| Draft of the first design | 47 |
| Real post, reworded by the model with nothing left out | 74 |

The wording of the model is the signal. Typos, missing facts, and single patterns are not. The model had to avoid all sequences of six words from the post, so 74 is probably higher than for a normal rewording.

| Material and prompt | Mean | Rated 50 or more |
| :--- | ---: | ---: |
| Own words in a different order, "arrange" | 15 | 0% |
| Own words, "arrange" | 17 | 0% |
| Own words, "arrange", no samples | 26 | 3% |
| Flat notes and four answers in own words | 32 | 17% |
| Own words, "write it in my voice" | 42 | 43% |
| Flat notes, built from pieces of the samples | 43 | 47% |
| Own words, plain prompt | 55 | 67% |
| Flat notes, "write it in my voice" | 61 | 90% |

What did not help, so the skill does not do it:

- A script that finds sentences in the model's wording, and a repair of these sentences: 41 against 30 before the repair.
- One longer prompt for all kinds of material: 30 against 22 for the short one.
- To show the writer its own failed attempts, or to plan each sentence on a sentence of the samples: no gain against the first design.
- Ten samples in place of three, or samples and `STYLE.md` in place of one of them: no measurable difference when the user's own words are there.

#### Run 2: the first design against best of three drafts

- Date: 2026-12-22
- Commit: 594ef73
- Command: `python3 benchmark.py run --name 2026-12-22-best-of-3 --posts 3 --arms skill,samples-best-of-3 --ratings-per-draft 4` in `evals/write-like-me/benchmark/`
- Claude Code: 2.1.355. Writer and judges: default model of the session
- 7 test blogs, 18 posts that no earlier run had used, 288 ratings. The voices are the ones from run 1

| Text | Posts | Mean probability "machine" (95%) | Rated 50 or more | Habit distance | Function-word distance | Copied from the real post |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| real post | 18 | 5 (4 to 6) | 0% | 0.90 | 0.91 | - |
| skill | 18 | 54 (50 to 57) | 78% | 0.75 | 0.81 | 1.1% |
| samples-best-of-3 | 18 | 59 (56 to 62) | 99% | 0.90 | 0.90 | 1.1% |

`samples-best-of-3` is the simple alternative: give the model ten samples, let it write three drafts, and let it choose one blind.

1. **The skill is better than the simple alternative**: -5.4 (95% interval -7.4 to -3.1), lower on 14 of 18 posts and on 6 of 7 blogs. We set the rule before the run: the skill wins only if this interval excludes zero.
2. The result does not depend on one blog. If one blog is left out, the difference is between -4.8 and -6.5.
3. **The gain is small.** Judges still rate 78% of the skill drafts as "machine" (50 or more), and no real post.
4. The run stopped at its cost limit of 80 USD before the judges started. We ran the judges after that with a new limit. No rating was known at that time. The total cost was 87 USD.

#### Run 1: the skill before the change of the writer prompt

- Date: 2026-12-22
- Command: `python3 benchmark.py run --name 2026-12-22 --jobs 8` in `evals/write-like-me/benchmark/`
- Claude Code: 2.1.355. Writer and judges: default model of the session
- 7 test blogs, 14 posts that no earlier run had used, 254 ratings
- Skill version: before the change in "Compared versions" below. In this version, the skill had no advantage over `samples-best-of-3`

| Text | Posts | Mean probability "machine" (95%) | Rated 50 or more | Habit distance | Function-word distance | Copied from the real post |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| real post | 21 | 5 (4 to 5) | 0% | 0.88 | 0.98 | - |
| skill | 14 | 58 (55 to 60) | 90% | 0.79 | 0.91 | 1.4% |
| samples-best-of-3 | 14 | 58 (55 to 61) | 86% | 0.89 | 0.94 | 1.7% |
| plain | 14 | 73 (71 to 75) | 100% | 1.07 | 0.97 | 1.2% |

A low distance means that the text is close to the measured habits of the blogger.

1. **The skill is better than a plain prompt** (14 of 14 posts), **but not better than the simple alternative**: give the model ten samples, and let it write three drafts and choose one blind (7 of 14 posts, same mean).
2. The skill drafts are nearest to the blogger's measured habits, but the judges do not reward that.
3. No arm comes near the real posts.

**Why this differs from the development experiment.** An earlier test on the same 7 blogs, with other posts, gave 40 for the skill, 61 for one draft with samples, and 72 for a plain prompt. That test did not run the skill as a user does. An experiment script started each writer, and each writer read `SKILL.md` and did the checks itself. In the benchmark, the main agent writes its own summary of the skill as a prompt for each writer, with a long list of rules. We rated the old and the new skill drafts again in one panel: 50 for the old ones, 58 for the new ones, and 63 for the old drafts with samples only. So a part of the difference came from the set of texts in the panel, and a part probably comes from how the writers get their instructions. The posts were different, so this is not proof. The benchmark is the result that counts for users.

#### Compared versions

Each row compares two versions of the skill on the 10 development blogs in one panel, with the same voices (`--set dev --compare-ref <commit>`).

| Date | Change | Before | After | Difference (95%) | Better on |
| :--- | :--- | ---: | ---: | ---: | ---: |
| 2026-12-22 | Each writer gets a short fixed prompt and reads `SKILL.md`, in place of a summary by the main agent | 53 | 47 | -5.5 (-9.7 to -0.8) | 8 of 10 posts |

The gain is small, and the evidence is weak (one post for each blog, sign-flip test p = 0.05). We kept the change. Run 2 above agrees with it: the skill was level with `samples-best-of-3` before the change and is better after it. The two runs used different posts, so this is not a direct proof.

### Development Experiment

This experiment produced the first design of the skill. These results come from the 10 development blogs and from the experiment script described above. Each row is from one panel.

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

- All judges are language models of the same family as the writer. No person took part. The benchmark can collect ratings from people, but nobody did this yet.
- The readers that choose a draft are also models of this family, in the skill and in `samples-best-of-3`.
- Means of different panels are not comparable, because judges rate a text against the others in the set.
- We stopped after 18 of 20 planned rounds, because the last seven gave no improvement.
- The writer had only flat notes. Real notes with the user's own phrases can give other results.
