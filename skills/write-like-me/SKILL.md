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
- The user has a finished text that must sound less like a machine: read [references/revise-text.md](references/revise-text.md).
- A definition exists, and the user wants a new text: continue with Step 1.

## Step 1: Get the substance

Generic content is the strongest machine signal, and only the writer can fix it. Ask the writer to ramble: rough notes, voice memos, and chat messages in their own words are better than an outline, because they contain phrases that nobody else would use. Keep those phrases in the text. Collect what the piece must contain: the point, the facts, the names and numbers, what happened, what they think, who reads it, and the length.

If important material is missing, stop and ask for it before you write anything. Send one short message with at most five questions, each about one thing. Ask for particulars: "what did the error say?", "who was in the room?". Do not send an outline or a frame with blanks: people fill a frame with the same generic sentences that it already has. If the user says that nobody can answer, write a shorter piece from what you have.

Never invent an experience, a quote, a number, or an opinion for the writer. It is their name on the text.

Completion criterion: every claim and story in the plan comes from the user or from a source you can name.

## Step 2: Load the voice

Whoever writes a draft does this step. If you give the drafts to subagents, go to Step 3 now.

Read all of `STYLE.md`. Then read the two pairs that are closest to this piece: first the notes in `pairs/`, then the sample with the same name. Observe the step from one to the other: which notes the writer crams together, which one gets a whole paragraph, which one stays a flat sentence, and where the one joke is. Then read two more complete samples.

Completion criterion: you can say what this writer does with a plain note most of the time.

## Step 3: Write drafts on the writer's own structure

Your own way to build a sentence and a paragraph is the machine signal, so borrow the building from the writer. Write three complete drafts from the notes: two by the first route with different paragraphs, and one by the second. Use the strongest model that you have: weaker models were caught far more often in tests.

Give each draft to its own subagent if you can, because a second draft in the same context copies the first one. Send exactly this prompt and fill in only the angle brackets. Do not summarize the skill, the voice, or the notes, and do not add advice: a list of extra rules makes the text stiff.

> Read `<full path of this SKILL.md>`. You are one of three writers. Do Steps 2, 3, and 4 yourself for one draft by route `<1 or 2>`, without subagents. `<Only for the second draft by route 1: Another writer takes the most obvious paragraphs, so choose others.>` Voice folder: `<path>`. Notes: `<path>`. Length: `<words>`. `<Limits that the user gave, in the user's words.>` Save the draft to `<path>`: first line "# title", then only the post. Do not read the other drafts. Reply only with "done".

The routes:

1. **From paragraphs.** For each group of notes, find a paragraph in the samples that does the same job. Borrow its construction: sentence lengths, clause order, connectors, where the reaction is, how it stops. Look in all samples, and use at least three of them.
2. **From one sample.** Take the one sample that is closest in kind and length. Walk through it from the first paragraph to the last, and give this post the same proportions: how long it waits before the point, which part swells, which part is one line, where it wanders off, how it leaves. Do not borrow its opening words or its jokes. The notes keep their order, so stretch or shrink the parts and not the sequence.

Follow the corrections in `STYLE.md`, each one where the notes give it a natural place. Beyond that:

- Use this writer's words. Technical terms and odd phrases in the notes probably come from the writer: keep them. Replace the neutral wording between them.
- A clipped note is not a clipped sentence. "Parking: hopeless" tempts you to write "As for parking, it was hopeless." The writer says it in passing, in a loose sentence with its neighbours: "we got there late because parking is always hopeless on a Saturday and then the soup was gone".
- Keep the order of the notes, the strength of each claim, and the length (within 10%). Stop at the last note.
- Never invent a fact, an event, an opinion, or words for a named person. Never copy eight words in a row from a sample.

Completion criterion: three complete drafts are saved as separate files.

## Step 4: Check the facts and the alarms

Whoever wrote a draft does this step for it.

1. Compare each draft with the notes. Delete each fact, event, and opinion that the notes do not hold, and add what is missing.
2. Run `python3 scripts/style_stats.py check --fingerprint ~/.writing-style/<voice>/fingerprint.json <draft>`. Remove only machine phrases and sequences that are copied from the samples (fixed formulas such as sign-offs can stay).
3. Run `python3 scripts/machine_score.py --samples ~/.writing-style/<voice>/samples <draft>`. It is an alarm and not a target. Below 3 it says nothing, so change nothing because of it. Above 3, the draft slid into small, chatty, tidy clauses ("it", "there's", "one", "so", "which is"): write its worst paragraphs again from the notes, each on the construction of a sample paragraph, until the score is below 3. Do not exchange single words, and ignore the topic words in its lists.
4. Read the draft next to one sample. Where a sentence is more formal, more complete, or more careful than this writer would say it, say it as they would.

Do not rewrite a draft to improve any other number. In tests, that made the text stiff and not more human.

Completion criterion: each draft has no copied sequences except formulas, no invented facts, a score below 3, and the length of the notes.

## Step 5: Let blind readers choose

You cannot judge your own drafts. For each draft, run `python3 scripts/lineup.py --samples ~/.writing-style/<voice>/samples --out <folder> <draft>` twice, with a new folder each time. Start one new subagent for each folder. It gets only the folder and the prompt in [references/blind-reader.md](references/blind-reader.md). The draft with the lowest mean rating wins. In tests, these ratings agreed with independent judges, and the draft that they chose was close to the best one. Without subagents, read a sample, then the drafts, and take the one where you hear the writer think.

Do not edit a draft to answer the readers, and do not tell a new writer what they objected to. In tests, both made the text easier to catch. If every draft has a mean above 60, tell the writer which notes are dry, ask for the story behind them, and draft again.

Completion criterion: the draft with the lowest mean rating is chosen, and its text is unchanged since the readers read it.

## Step 6: Deliver

Give the text first. After it, write at most three short lines: anything in the text that did not come from the notes (say from which sample it comes), and the one or two details from the writer that would help most. Do not describe how you made it. If they change the text, compare their version with yours and add what you learn to `STYLE.md`.
