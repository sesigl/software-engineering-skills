---
name: write-like-me
description: Writes posts, articles, emails, and docs that sound like the user, because it arranges the user's own words and adds almost none. Stores the user's writing voice on their machine, gets rough material from them by dictation or a few questions, and turns it into a finished text. Use when the user says "write like me", "learn my writing style", "sound like me", "make this less AI", "remove the AI slop", "humanize this", or asks for a draft in their own voice.
license: MIT
author: Sebastian Sigl <akrillo89@gmail.com>
---

# Write Like Me

Readers recognize a machine by its wording. In tests, even a real post was caught after a model reworded it, and no list of forbidden patterns helped. So **the writer supplies the words, and you arrange them.**

The voice of the writer is in `~/.writing-style/<voice>/`: `samples/` holds texts that they wrote, and `STYLE.md` says how they write. If it does not exist, do "Learn a voice" first. Without samples, continue with their material alone: that still works better than your own wording.

Use only the voice of the user, or of a person who agreed to it. If the user wants to pass a text off as written by somebody else, say no and offer a text in the user's own name.

## 1. Get their words

Ask the user to tell you the piece as they would tell a friend: by voice memo or typed fast, with fragments, in any order, not polished. Rough is better than an outline, because only their own phrases sound like them.

If they gave you only a topic, flat notes, or a text that a machine wrote, you have facts at best and no words yet. Do not draft. Send one short message with at most five questions. Each question is one short sentence with one question mark and asks for one particular thing: what happened, what surprised them, what they think of it, what somebody said. Ask them to answer the way they talk.

Never invent an experience, a fact, a quote, or an opinion for them.

If they cannot answer, go on with what you have, and say at the end that the text will sound less like them for that reason.

## 2. Arrange

Read `STYLE.md` and three to ten samples of the same type. Then write the text once, by this instruction:

> Make the finished text with as little wording of your own as possible. Keep the writer's words, phrases, and odd constructions as they are. Drop only fillers, false starts, and repeats. Find the order in which this writer would tell it. Add only what is needed to make whole sentences and to connect them, and connect things the way this writer does in the samples. Do not explain, do not smooth, do not add an introduction, a moral, or a closing line. Never add a fact or an opinion. If the material is short, the text is short.

Flat notes and machine text are facts and not wording. Put such a fact into the text with pieces that the writer has used in the samples: runs of two to seven words, their connectors, their plain verbs, their ways to open and leave a sentence. Take what they have used, also when it is plainer or clumsier. Never copy eight words in a row from a sample.

Then compare the text with the material once: add a fact that is missing, and delete one that is not theirs. Change nothing else. In tests, each further round of checks and repairs made the text sound more like a machine.

## 3. Deliver

Give the text first. After it, name in one or two lines the place where the most wording is yours, and ask how they would say it. Put their answer in as it is.

If they change the text, save their version in `samples/`, and add to `STYLE.md` what they changed, with your line next to theirs.

## Learn a voice

1. Ask for texts that the user wrote without AI help, of the type that they want to write. Three are enough, ten are better. Texts from before 2023 are the safest. Say that everything stays in `~/.writing-style/<voice>/` on their machine.
2. Save them unchanged in `samples/`, one Markdown file each. Remove only what is not theirs, such as navigation and long quotes.
3. Read them all and write `STYLE.md`, at most 60 lines, almost all of it quotes: how they open and stop, how they connect sentences and paragraphs, a sentence that crams several facts together, three ordinary paragraphs, words and fillers that come back, format and spelling. Do not describe ("warm, conversational"): quote.
