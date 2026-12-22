# Learn a voice

Three things teach a voice: complete samples, pairs (flat notes next to the text that the person made of them), and corrections from a rehearsal. `STYLE.md` holds what these cannot show by themselves. Keep it under 150 lines, because a long list of quirks produces a parody.

## 1. Collect samples

Ask for texts that the person wrote without AI help: 8 to 15 pieces, at least 5,000 words in total, of the type that they want to write. Accept files, folders, or URLs. Three pieces are the minimum. Texts from before 2023 are the safest choice. Different types (emails, posts, docs) are different voices, so give each type its own `<voice>` folder.

Copy the texts without changes to `~/.writing-style/<voice>/samples/`, one Markdown file for each text. Remove navigation, comments, and boilerplate.

Run `python3 scripts/style_stats.py build --out ~/.writing-style/<voice>/fingerprint.json ~/.writing-style/<voice>/samples/*.md`.

## 2. Make pairs

Choose four typical samples. Give each one to a subagent with a fresh context, and ask for the notes that the writer could have had before writing: every fact, name, number, event, feeling, and opinion, in order, in flat telegraphic words, with none of the writer's phrasing. Save them as `pairs/<sample name>`. Do not read two of the four samples yet: they are for the rehearsal. Without subagents, make the notes yourself and rehearse in a later session.

## 3. Study and write STYLE.md

Read all the other samples completely. Record what this person does that a competent stranger would not do. "Conversational and warm" describes a million people. "Starts with an excuse for not posting" describes one. Support each claim with a short quote and a count ("in 7 of 10").

1. **Who is talking.** What they assume about the reader, how sure they sound, what they care about.
2. **Openings and endings.** The first two and the last two sentences of five samples, copied, then the pattern.
3. **Movement.** How a paragraph follows the previous one. Where they digress, jump, repeat, cram, or leave a thought unfinished.
4. **Temperature.** Which share of the paragraphs has a joke, an image, or a strong feeling, and which share is plain. Copy three ordinary paragraphs in full. They are the model for most of a draft.
5. **Phrase bank.** 30 to 50 short phrases that occur in at least two samples, grouped by job, with counts. Include dull connectors, fillers, and clichés. A phrase that occurs once is not a habit.
6. **Format and punctuation.** Headings, bold, lists, links, dashes, emoji, spelling variant, fixed formulas such as a sign-off.
7. **Looseness.** One crammed sentence, one word repeated close by, one clumsy construction, with counts. List typos separately: a draft does not copy them.
8. **Never.** What a typical writer of this type of text does and this person does not.

## 4. Rehearse

Draft the two unread samples from their notes with Steps 2 and 3 of `SKILL.md` (one draft each is enough). Then open the originals and compare paragraph by paragraph. Look for what is systematic: where your draft was livelier, flatter, tidier, longer, or more explained than the person was.

Write a **Corrections** section at the top of `STYLE.md`: five to eight rules, each with your line next to theirs. Two texts are thin evidence, so check each rule against all samples and write the count next to it. Delete a rule that fewer than half of the samples support, and say where a rule does not apply (for example, only in stories). For example: "You ended 5 of 7 paragraphs on a punchline. They did it once: '...' / '...'". These corrections are the most valuable part of the definition, because they are about your habits, not about theirs.

Completion criterion: `STYLE.md` starts with corrections that quote both texts, and every other claim has a quote or a count.
