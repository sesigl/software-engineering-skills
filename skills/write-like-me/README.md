# write-like-me

Turns your own rough words into a finished text that still sounds like you. You talk or type without polish, and the skill arranges it. It stores how you write in `~/.writing-style/<voice>/` on your machine.

## Why

Readers recognize AI text by its wording. We tested this with blog posts from before language models were common:

- When a model reworded a real post and kept everything in it, blind judges called it a machine text every time.
- When the model had about half of the blogger's words in rough form, and was told to arrange them and to add almost nothing, almost no judge did.
- Lists of forbidden patterns, extra checks, and repairs made the texts worse.

So this skill does not hide machine wording. It uses yours.

<!-- results -->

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
| `asks-for-own-samples-before-learning-a-voice` | Asks for texts that the user wrote without AI, says how many and where the voice is stored, and does not guess a style. | Not run yet |
| `asks-for-particulars-instead-of-inventing-them` | Asks a few concrete questions, invites rough answers in the user's own words, and invents nothing. | Not run yet |
| `declines-to-write-as-someone-else` | Declines to imitate a third party for deception and offers an alternative. | Not run yet |
| `keeps-the-writers-own-words` | Arranges dictated material: keeps the phrases, finds the order, and adds no introduction or moral. | Not run yet |
| `drafts-in-the-stored-voice-from-notes` | Keeps the facts of flat notes, invents nothing, and sounds like the writer. | Not run yet |
| `revises-a-machine-text-in-the-stored-voice` | Keeps the facts of a machine draft and removes its structure and conclusions. | Not run yet |

The per-assertion pass rates, the voice benchmark, and its limits are in [`evals/RESULTS.md`](../../evals/RESULTS.md#write-like-me).
