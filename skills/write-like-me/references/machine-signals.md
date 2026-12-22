# Machine signals

Use this list to read a finished text, not to steer a draft. In tests, writers who steered by such a list became stiff. The style definition always wins: if the writer does one of these things, it is not a signal.

About 170 blind ratings of good imitations quoted the same few things again and again. It was almost never a word such as "delve". Usually two or three sentences gave a whole text away.

## The sentences that readers quote

- **Neat closer.** A short last sentence that lands: "The soup was gone. Obviously." "Two days." The writer stops in the middle of a practical matter.
- **Mirrored sentence.** "Cooks blame the waiters, and waiters blame the cooks." "I saw a lot of planning and not enough packing."
- **Clipped verdict.** A note that became an aphorism: "As for parking, it was hopeless."
- **Explained joke.** "The cat sat on the drawing, which was fitting, since the drawing was already wrong." The writer says "Then the cat sat on the drawing."
- **Joined-up reasons.** Each statement gets its reason in a tidy clause: "as that takes practice", "since I had no spare", "which is an odd thing to notice". One is normal, and one in each paragraph is a machine.
- **Careful paraphrase.** A considered synonym where people grab the worn phrase: "they appeared keen to be rid of it". People write "they couldn't get rid of it fast enough".
- **Flattened exchange.** Speech, a shout, or a "you" becomes a report: "I asked if the shop was open, and he said that it was not."
- **Announced list.** "I have two thoughts on this." "The next issue is".
- **Stated feeling.** "which fascinated me", "I was thrilled when". The writer shows it with a word or a punctuation mark.

## The shape of the whole text

- **Equal polish.** All items have the same length and grammar, and all paragraphs the same weight. People pour six things into one paragraph and give the next thing one line.
- **Repaired gaps.** Each thing is introduced before it is used, and each point is connected to the next. People jump, and leave a reference unexplained.
- **Even logic.** Both sides of a comparison get equal words, and each step is stated.
- **Performance.** Every sentence is lively or typical of the writer. Real posts are mostly ordinary and get excited once or twice.
- **Conclusion.** The last paragraph says what it all meant, or returns to the opening.
- **Softened wording.** A crude, silly, or exaggerated thing becomes tasteful.

## What the score measures

`machine_score.py` is a linear classifier. It learned from posts that people published before 2020 and from machine versions of the same posts. For authors that it had not seen, it gave the machine document the higher score in 86 of 100 random pairs. The number is the distance from the writer's own texts.

Use it as an alarm. In tests with 85 drafts, blind readers rated all drafts below 3 alike, and drafts above 4 clearly worse. A lower score below 3 does not mean a better text, and the writer's own posts sometimes reach 3.5. Topic words also move it. Quotes and code that must stay can appear in its list of paragraphs: ignore them.
