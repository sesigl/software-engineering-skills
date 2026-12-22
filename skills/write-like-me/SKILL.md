---
name: write-like-me
description: Learns a person's writing voice from texts they wrote and stores it as a style definition on their machine, then drafts or revises posts, articles, emails, and docs that read as if that person wrote them. Combines the stored voice with a measured fingerprint, machine-text signals, and revision passes. Use when the user says "write like me", "learn my writing style", "sound like me", "make this less AI", "remove the AI slop", "humanize this", or asks for a draft in their own voice.
license: MIT
author: Sebastian Sigl <akrillo89@gmail.com>
---

# Write Like Me

Text reads as human when it contains things only this writer would say, in the shape this writer gives them. Removing suspicious words does not do that. The voice comes from the samples, the substance comes from the writer, and the checks only catch what slipped.

The style definition lives in `~/.writing-style/<voice>/`:

- `STYLE.md`: corrections from a rehearsal, then how the person writes, with quotes as evidence
- `samples/`: the original texts, unchanged
- `pairs/`: flat notes for some samples, so that you can see what the person makes of plain facts
- `fingerprint.json`: measured habits from `scripts/style_stats.py`

Use the voice of the user, or of a person who agreed to it. If the user asks for the voice of a third party in order to pass the text off as theirs, say no and offer a neutral draft.

## Choose the path

- No style definition exists, or the user gives new samples: read [references/learn-voice.md](references/learn-voice.md) and do it first.
- A definition exists: continue with Step 1.

## Step 1: Get the substance

Generic content is the strongest machine signal, and only the writer can fix it. Ask the writer to ramble: rough notes, voice memos, and chat messages in their own words are better than an outline, because they contain phrases that nobody else would use. Keep those phrases in the text. Collect what the piece must contain: the point, the facts, the names and numbers, what happened, what they think, who reads it, and the length.

If important material is missing, ask for it in one short message with at most five questions. Ask for particulars: "what did the error say?", "who was in the room?". If nobody can answer, write a shorter piece from what you have.

Never invent an experience, a quote, a number, or an opinion for the writer. It is their name on the text.

Completion criterion: every claim and story in the plan comes from the user or from a source you can name.

## Step 2: Load the voice

Read all of `STYLE.md`. Then read the two pairs that are closest to this piece: first the notes in `pairs/`, then the sample with the same name. Observe the step from one to the other: which notes the writer crams together, which one gets a whole paragraph, which one stays a flat sentence, and where the one joke is. Then read two more complete samples.

Completion criterion: you can say what this writer does with a plain note most of the time.

## Step 3: Write three drafts

Read [references/machine-signals.md](references/machine-signals.md). Then read the corrections in `STYLE.md` again. They were measured on this writer, so they win over the general rules here. They show a tendency, not a quota: apply one where the notes give it a natural place.

Write three complete drafts, each one fresh from the notes, without a look at the previous one. Do to these notes what the writer did to the notes in the pairs:

- **Do not improve the order.** No stronger opening, no more logical place for a point. An aside in an odd position stays there. Lists, reviews, questions, and recipes keep their format.
- **Put statements side by side.** Leave out the "because", "so", or "which means" that explains how two notes connect. Some notes share a sentence, some become a fragment, and one gets far more space than the others.
- **Keep the exact term, change the flat wording.** Technical terms, compounds, and odd phrases in the notes probably come from the writer. Say the neutral wording between them as the writer would, with the writer's usual size of words.
- **Say a joke in passing.** It is a few words inside a sentence, without a setup and without an explanation.
- **Add no markers.** A pet phrase, an exclamation, or a closing question belongs in the text only where the notes hold that reaction. Stop at the last note, without a lesson.

A new event, fact, quote, or opinion is invention. A reaction that the notes hold, at the writer's strength, is not.

Completion criterion: three complete drafts are saved as separate files.

## Step 4: Choose

1. Run `python3 scripts/machine_score.py --samples ~/.writing-style/<voice>/samples <drafts>`. It shows how far each draft is from the writer's own texts. Reject a draft above 3. Below that, choose the draft that explains least and sounds least finished, and take blunter sentences from the others.
2. If all drafts are above 3, look at the words that they use too much and too little. Many "it", "there's", "one", "so", "which is" and few nouns, "as", "-ing" openings, and parentheses mean small, spoken, tidy clauses. Write the worst paragraphs again with the sentence construction of a sample. Do not exchange single words.
3. Run `python3 scripts/style_stats.py check --fingerprint ~/.writing-style/<voice>/fingerprint.json <draft>`. Remove machine phrases and sequences copied from the samples, except fixed formulas such as sign-offs. Correct a gross error in length or shape. Ignore the rest: the writer's own new posts have two to seven habits outside the range.

Completion criterion: one draft with a score below 3, no copied sequences except formulas, and no invented facts.

## Step 5: Lineup test

You cannot judge your own draft, so let a reader with a fresh context do it. Run `python3 scripts/lineup.py --samples ~/.writing-style/<voice>/samples --out <folder> <draft>`. Start a subagent that gets only the folder and the prompt in [references/blind-reader.md](references/blind-reader.md).

- The reader picks a real sample: the draft passes.
- The reader picks the draft: repair the quoted places and the same weakness in other places. Prefer to delete or to go back to a blunter earlier version. A repair that adds words usually makes it worse. Then test once more with a new reader.

Stop after two readers. Without subagents, read one sample and then the draft, and mark what a stranger would mark.

Completion criterion: a reader picked a real sample, or two readers were used and their quoted places are repaired.

## Step 6: Deliver

Give the text. Then list separately, in a few lines, any gap where a detail from the writer would help. If they change the text, compare their version with yours and add what you learn to `STYLE.md`.
