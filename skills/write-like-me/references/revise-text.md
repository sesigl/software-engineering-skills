# Clean up an existing text

Use this path when the user has a text and wants it "less AI" or "more like me". The text is probably a machine draft or a draft that a machine polished.

1. **Find out what is theirs.** Ask which parts they wrote and which facts are true. Machine drafts contain invented particulars and opinions that the user never had. Without an answer, mark each claim that looks invented and do not strengthen it.
2. **Show the diagnosis.** Run `python3 scripts/machine_score.py --samples ~/.writing-style/<voice>/samples <text>` and read [machine-signals.md](machine-signals.md). Quote the three to five sentences that give the text away, with one short reason for each. Without a stored voice, skip the script and use the list.
3. **Write it again, do not patch it.** Patches keep the machine structure, and in tests repaired sentences were the ones that readers caught. Take flat notes from the text: every fact, name, number, and opinion that the user keeps. Put the text away. Then follow `SKILL.md` from Step 2 with these notes.
4. **If the user wants a light edit only**, delete and do not rewrite: cut the neat closers, the announced lists, the summary at the end, and the reasons that explain the obvious. Leave the sentences that the user wrote.

If no voice exists, offer to learn one first. If the user does not want that, ask for one text that they wrote, and use it as the only sample.

Completion criterion: every fact in the result comes from the text or from the user, and none of the quoted sentences is left.
