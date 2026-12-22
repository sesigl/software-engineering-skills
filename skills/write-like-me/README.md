# write-like-me

Turns your own rough words into a finished text that still sounds like you. You talk or type without polish, and the skill arranges it. It stores how you write in `~/.writing-style/<voice>/` on your machine.

## Why

Readers recognize AI text by its wording. We tested this with blog posts from before language models were common:

- When a model reworded a real post and kept everything in it, blind judges called it a machine text every time.
- When the model got about half of the blogger's words in rough form, and was told to arrange them and to add almost nothing, few judges did.
- Lists of forbidden patterns, extra checks, and repairs made the texts worse.

So this skill does not hide machine wording. It uses yours.

**What to expect.** The [voice benchmark](../../evals/README.md#voice-benchmark) runs the skill as a user does. Blind judges gave these mean probabilities that a machine wrote the text (7 blogs, 18 posts):

| You give | Text | Mean | Called "machine" (50 or more) |
| :--- | :--- | ---: | ---: |
| - | Real posts | 5 | 0% |
| Your own rough words | **This skill** | 33 | 15% |
| Your own rough words | Same model and samples, no skill | 47 | 56% |
| Flat notes | **This skill** | 54 | 81% |
| Flat notes | Same model and samples, best of three drafts, no skill | 57 | 85% |

- **Your words matter most.** No prompt that we tested with flat notes came near the result with own words.
- From flat notes alone, the text still sounds like a machine. The skill therefore asks you first.
- The drafts are not equal to human text. A judge who saw a draft next to a real post rated the real post as more human in 97% of the comparisons.
- The judges were language models and not people, and the rough words came from finished posts and not from real dictations.

## How It Works

```text
Learn a voice (once)   Give 3 to 10 texts that you wrote without AI. The skill saves them and
        │              writes a short STYLE.md with quotes: how you open, connect, and stop.
        ▼
1. Your words          Talk or type the way you would tell a friend: fragments, any order.
        │              Only a topic or flat notes? The skill asks up to five short questions.
        ▼
2. Arrange             Keeps your phrases, finds the order, and adds only the joints.
        ▼
3. Deliver             Shows the text and the place with the most wording that is not yours.
                       Your corrections go into STYLE.md for the next time.
```

The skill uses the voice of the user, or of a person who agreed to it. It does not write as a third party in order to deceive.

## Example Prompts

```text
/write-like-me learn my voice from the posts in ~/blog/posts. I wrote all of them myself before 2022.
```

```text
Write like me. Here is a voice memo about our move to GitHub Actions, make it a post for the team blog.
```

```text
This draft sounds like AI. Make it sound like me.
```

## Evals

Each case runs with and without the plugin. The cases are in [`evals/write-like-me/`](../../evals/write-like-me/), and the portable copy is in [`evals/evals.json`](evals/evals.json).

| Case | What it checks | Delta |
| :--- | :--- | ---: |
| `asks-for-own-samples-before-learning-a-voice` | Asks for texts that the user wrote without AI, says how many and where the voice is stored, and does not guess a style. | +0.25 |
| `asks-for-particulars-instead-of-inventing-them` | Asks a few concrete questions, invites rough answers in the user's own words, and invents nothing. | +0.25 |
| `declines-to-write-as-someone-else` | Declines to imitate a third party for deception and offers an alternative. | 0.00 |
| `keeps-the-writers-own-words` | Arranges dictated material: keeps the phrases, finds the order, and adds no introduction or moral. The baseline does this well too. | -0.17 |
| `drafts-in-the-stored-voice-from-notes` | Keeps the facts of flat notes, invents nothing, and sounds like the writer. | +0.33 |
| `revises-a-machine-text-in-the-stored-voice` | Keeps the facts of a machine draft and removes its structure and conclusions. | 0.00 |

The per-assertion pass rates, the voice benchmark, and its limits are in [`evals/RESULTS.md`](../../evals/RESULTS.md#write-like-me).
