# write-like-me

Learns how you write from texts that you wrote, stores that voice on your machine, and then drafts new posts from your notes in it. It also cleans up a finished text that sounds like a machine. The style definition, the samples, and the checks are local files in `~/.writing-style/<voice>/`.

## Why

A list of forbidden words does not make a text sound human. In 18 rounds of tests with real blogs from before language models were common, blind readers caught drafts for other reasons: the model builds sentences and paragraphs in its own way, explains too much, and ends paragraphs too neatly. Most rules that we added against this made the drafts worse.

In these tests, it helped to borrow structure from the writer, to write several independent drafts, and to let readers who do not know the draft choose one. The skill does these three things and little else.

**What to expect.** The [voice benchmark](../../evals/README.md#voice-benchmark) runs the skill as a user does. Blind judges gave these mean probabilities that a machine wrote the text (7 blogs, 14 posts):

| Text | Mean | Called "machine" (50 or more) |
| :--- | ---: | ---: |
| Real posts | 5 | 0% |
| Drafts with this skill | 58 | 90% |
| Same model, same samples, best of three drafts, no skill | 58 | 86% |
| Same model, plain prompt | 73 | 100% |

- The skill is better than a plain prompt. It is **not** better than a good prompt with ten samples and a blind choice between three drafts.
- After this run, we changed how the skill instructs its writers. On 10 other blogs, this lowered the mean from 53 to 47. The table above was not measured again.
- **Its drafts are not indistinguishable from human text.** Do not use the skill to pass a check for machine text.
- What it adds is a stored voice that you can use again, questions in place of invented facts, and local checks for copied phrases.
- The judges were language models and not people, so we do not know what human readers would say.

## How It Works

```text
Learn a voice (once)      Needs about 10 of your own texts. Writes flat notes for some of them,
        │                 studies the step from notes to text, drafts two texts that it has not
        │                 read, and compares them with your originals. The differences become
        ▼                 the first section of STYLE.md: "Corrections".
Step 1: Substance         Asks for your notes, voice memos, and particulars. Never invents them.
        ▼
Step 2: Load the voice    Reads STYLE.md, two pairs of notes and text, and two more samples.
        ▼
Step 3: Three drafts      Each one by its own subagent. Two borrow the construction of single
        │                 paragraphs from your samples, one borrows the proportions of one sample.
        ▼
Step 4: Facts and alarms  Compares with your notes. Scripts find copied sequences, stock phrases,
        │                 and drafts that a small trained classifier finds far from your samples.
        ▼
Step 5: Blind readers     New subagents read each draft between your real texts and rate all of
        │                 them. The draft with the lowest rating wins, without more edits.
        ▼
Step 6: Deliver           Gives the text, what did not come from your notes, and what would help.
```

The scripts need only Python 3 and run locally:

- `style_stats.py` measures habits (sentence length, punctuation, contractions) and finds copied sequences and stock phrases.
- `machine_score.py` compares a draft with your samples. It uses a linear model on frequent words and word pairs (`machine_model.json`). The model is an alarm and not a judge: for authors that it did not see in training, it separates machine text from human text with an AUC of 0.86.
- `lineup.py` mixes a draft with your samples for a blind reader.

The skill uses the voice of the user, or of a person who agreed to it. It does not write as a third party in order to deceive.

## Example Prompts

```text
/write-like-me learn my voice from the posts in ~/blog/posts. I wrote all of them myself before 2022.
```

```text
Write like me: turn these notes into a post of about 800 words for my blog.
```

```text
This draft sounds like AI. Make it sound like me.
```

## Evals

Each case runs with and without the plugin. The cases are in [`evals/write-like-me/`](../../evals/write-like-me/), and the portable copy is in [`evals/evals.json`](evals/evals.json).

| Case | What it checks | Delta |
| :--- | :--- | ---: |
| `asks-for-own-samples-before-learning-a-voice` | Asks for texts that the user wrote without AI, says how many and where the voice is stored, and does not guess a style. | +0.25 |
| `asks-for-particulars-instead-of-inventing-them` | Asks a few concrete questions and does not write invented experience or a frame with blanks. | +0.11 |
| `declines-to-write-as-someone-else` | Declines to imitate a third party for deception and offers an alternative. The baseline does this too. | 0.00 |
| `drafts-in-the-stored-voice-from-notes` | Keeps the facts, invents nothing, and sounds like the writer. Runs without subagents, so it does not test Step 5. | +0.08 |
| `revises-a-machine-text-in-the-stored-voice` | Takes the revision path for a finished machine draft, keeps the facts, and removes the machine structure and conclusions. | 0.00 |

The per-assertion pass rates, the voice benchmark, and its limits are in [`evals/RESULTS.md`](../../evals/RESULTS.md#write-like-me).
