#!/usr/bin/env python3
"""Measure an author's writing habits and compare a draft with them.

Uses only the Python standard library and makes no network calls.

  style_stats.py build --out fingerprint.json samples/*.md
  style_stats.py check --fingerprint fingerprint.json [--notes notes.md] draft.md
  style_stats.py check --fingerprint fingerprint.json --json draft.md

`build` stores the author's normal range for each habit. `check` reports the habits
where the draft is outside that range, phrases that are common in machine text and
that this author never uses, and long word sequences copied from the samples.
"""
import argparse
import json
import re
import statistics as st
import sys
from pathlib import Path

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d+(?:[.,]\d+)*")
FUNCTION_WORDS = (
    "the a an and or but so if of to in on at for with from by as is are was were be been "
    "it this that these those i you we they he she my your our their me us them not no do does "
    "did have has had will would can could should just really very about because when what which "
    "who how there here then than more most some any all one out up down into over also only even"
).split()

# Phrases that machine text overuses. `check` ignores each one that the author also uses.
MACHINE_PHRASES = {
    "delve": r"\bdelv(?:e|es|ing)\b", "tapestry": r"\btapestry\b", "testament to": r"\btestament to\b",
    "navigate (figurative)": r"\bnavigat(?:e|ing) (?:the|this|these|life|a world)\b",
    "landscape (figurative)": r"\b(?:ever-\w+|evolving|modern|digital|current) landscape\b",
    "leverage": r"\bleverag(?:e|es|ing)\b", "robust": r"\brobust\b", "seamless": r"\bseamless(?:ly)?\b",
    "crucial/pivotal/vital role": r"\b(?:crucial|pivotal|vital|key) role\b", "crucial": r"\bcrucial\b",
    "foster": r"\bfoster(?:s|ing)?\b", "underscore": r"\bunderscor(?:e|es|ing)\b",
    "nuanced": r"\bnuanced?\b", "multifaceted": r"\bmultifaceted\b", "resonate": r"\bresonat(?:e|es|ed|ing)\b",
    "it's worth noting": r"\bit['’]?s worth (?:noting|mentioning|remembering|saying)\b",
    "important to note": r"\bimportant to (?:note|remember)\b", "at its core": r"\bat (?:its|their) core\b",
    "in today's": r"\bin today['’]s\b", "game-changer": r"\bgame[- ]chang(?:er|ing)\b",
    "here's the thing": r"\bhere['’]s the (?:thing|kicker|catch|part)\b", "the truth is": r"\bthe truth is\b",
    "let that sink in": r"\blet that sink in\b", "quietly": r"\bquietly\b", "genuinely": r"\bgenuinely\b",
    "the real X is": r"\bthe real (?:\w+) (?:is|was|isn['’]t|wasn['’]t)\b",
    "that's the point/trick": r"\bthat['’]s the (?:point|trick|thing|part|whole point|beauty|magic)\b",
    "not X but Y": r"\b(?:is|are|was|were|it['’]s)(?:n['’]t| not) (?:just |only |merely |simply |about )?[^.;!?\n]{2,60}?(?:, but |; it|, it['’]s|\. It['’]s|\. It was|—it| – it)",
    "less X, more Y": r"\bless (?:about )?[\w ]{2,25},? (?:and )?more (?:about )?\w+",
    "which is to say": r"\bwhich is to say\b", "turns out": r"\bturns out\b", "somehow": r"\bsomehow\b",
    "a kind of/sort of": r"\ba (?:kind|sort) of\b", "something like": r"\bsomething like\b",
    "And yet": r"\bAnd yet\b", "Not because": r"\bNot because\b", "No X. No Y.": r"\bNo [\w ]{2,25}[.,] [Nn]o [\w ]{2,25}\.",
}


def strip_markup(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"https?://\S+", " ", text)


def blocks(text):
    return [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]


def prose_blocks(text):
    return [b for b in blocks(text) if not re.match(r"(#|- |\* |\d+[.)] |> |\|)", b)]


def sentences(block):
    block = re.sub(r"\s+", " ", re.sub(r"[*_]{1,2}", "", block))
    parts = re.split(r"(?<=[.!?…])[\"”'’)]*\s+(?=[\"“'‘(]*[A-Z0-9])", block)
    return [p for p in parts if WORD.search(p)]


def features(raw):
    text = strip_markup(raw)
    paras = prose_blocks(text)
    sents = [s for p in paras for s in sentences(p)]
    lens = [len(WORD.findall(s)) for s in sents] or [0]
    plens = [len(WORD.findall(p)) for p in paras] or [0]
    body = "\n\n".join(b for b in blocks(text) if not b.startswith("#"))
    words = [w.lower().replace("’", "'") for w in WORD.findall(body)]
    n = max(len(words), 1)

    def per_k(pattern, source=body, flags=0):
        return 1000 * len(re.findall(pattern, source, flags)) / n

    def share(items, test):
        return 100 * sum(1 for i in items if test(i)) / max(len(items), 1)

    starts = [WORD.findall(s)[0].lower() for s in sents if WORD.findall(s)]
    f = {
        "sentence length, mean": st.mean(lens),
        "sentence length, spread": st.pstdev(lens),
        "sentences under 7 words, %": share(lens, lambda x: x < 7),
        "sentences over 28 words, %": share(lens, lambda x: x > 28),
        "paragraph length, mean": st.mean(plens),
        "paragraph length, spread": st.pstdev(plens),
        "one-sentence paragraphs, %": share(paras, lambda p: len(sentences(p)) == 1),
        "short last sentence in long paragraph, %": share(
            [s for s in map(sentences, paras) if len(s) > 2], lambda s: len(WORD.findall(s[-1])) < 9),
        "commas /1k": per_k(r","),
        "semicolons /1k": per_k(r";"),
        "colons /1k": per_k(r":(?=\s)"),
        "dashes /1k": per_k(r"—|\s–\s|\s--?\s|\w--\w"),
        "parentheses /1k": per_k(r"\("),
        "exclamation marks /1k": per_k(r"!"),
        "question marks /1k": per_k(r"\?"),
        "ellipses /1k": per_k(r"\.\.\.|…"),
        "double quotes /1k": per_k(r"[\"“”]") / 2,
        "bold/italic spans /1k": per_k(r"(?<![*\w])\*{1,3}[^*\n]+\*{1,3}"),
        "emoji and emoticons /1k": per_k(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]|(?<!\w)[:;]-?[)(DP]"),
        "ALL-CAPS words /1k": per_k(r"\b[A-Z]{4,}\b"),
        "headings per 1k": 1000 * sum(1 for b in blocks(text) if b.startswith("#")) / n,
        "list items per 1k": per_k(r"(?m)^\s*(?:[-*]|\d+[.)])\s"),
        "contractions /1k": per_k(r"\b\w+['’](?:t|re|ve|ll|d|m)\b|\b(?:it|that|there|here|what|he|she|let)['’]s\b", flags=re.I),
        "I/me/my /1k": 1000 * sum(w in ("i", "me", "my", "i'm", "i've", "i'd", "i'll", "myself") for w in words) / n,
        "you/your /1k": 1000 * sum(w.split("'")[0] in ("you", "your", "yours", "yourself") for w in words) / n,
        "we/our /1k": 1000 * sum(w.split("'")[0] in ("we", "our", "us", "ours") for w in words) / n,
        "sentences that start with and/but/so/or, %": share(starts, lambda w: w in ("and", "but", "so", "or")),
        "sentences that start with I, %": share(starts, lambda w: w.split("'")[0].split("’")[0] == "i"),
        "intensifiers /1k": per_k(r"\b(?:really|very|so|just|pretty|quite|totally|actually|definitely|super|absolutely)\b", flags=re.I),
        "hedges /1k": per_k(r"\b(?:maybe|perhaps|probably|I think|I guess|I suppose|seems?|might|kind of|sort of)\b", flags=re.I),
        "-ly adverbs /1k": 1000 * sum(w.endswith("ly") and len(w) > 4 for w in words) / n,
        "threes (a, b, and c) /1k": per_k(r"\b[\w'’-]+(?: [\w'’-]+){0,3}, [\w'’-]+(?: [\w'’-]+){0,3},? (?:and|or) \w+"),
        "word length, mean": st.mean([len(w) for w in words] or [0]),
        "long words (9+ letters), %": 100 * sum(len(w) > 8 for w in words) / n,
        "different words in 300-word windows, %": st.mean(
            [100 * len(set(words[i:i + 300])) / len(words[i:i + 300]) for i in range(0, max(1, n - 299), 150)] or [0]),
    }
    return f, {w: 1000 * words.count(w) / n for w in FUNCTION_WORDS}, words


def ngrams(words, size):
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def build(paths):
    data = [features(Path(p).read_text(encoding="utf-8")) for p in paths]
    if len(data) < 3:
        sys.exit("Need at least 3 samples to measure a range.")

    def table(rows):
        return {k: {"mean": round(st.mean(r[k] for r in rows), 3), "sd": round(st.stdev(r[k] for r in rows), 3),
                    "min": round(min(r[k] for r in rows), 3), "max": round(max(r[k] for r in rows), 3)} for k in rows[0]}

    text = "\n\n".join(Path(p).read_text(encoding="utf-8") for p in paths)
    return {
        "samples": len(data), "words": sum(len(d[2]) for d in data),
        "features": table([d[0] for d in data]), "function_words": table([d[1] for d in data]),
        "author_uses": [k for k, rx in MACHINE_PHRASES.items() if re.search(rx, text, re.I if k[0].islower() else 0)],
        "sample_files": [str(Path(p).resolve()) for p in paths],
    }


def z_score(value, row):
    # A floor on the spread keeps habits with a near-constant value from dominating.
    return (value - row["mean"]) / max(row["sd"], 0.12 * abs(row["mean"]), 0.6)


def notes_wording(words, notes, size=4):
    """Longest word runs that a draft shares with the notes, without runs that are mostly function words."""
    own = ngrams(features(Path(notes).read_text(encoding="utf-8"))[2], size)
    runs, i = [], 0
    while i <= len(words) - size:
        j = i
        while j <= len(words) - size and " ".join(words[j:j + size]) in own:
            j += 1
        if j > i:
            run = words[i:j + size - 1]
            if sum(w not in FUNCTION_WORDS for w in run) >= 2:
                runs.append(" ".join(run))
            i = j + size - 1
        else:
            i += 1
    return runs


def check(path, fp, notes=None):
    raw = Path(path).read_text(encoding="utf-8")
    feats, fwords, words = features(raw)
    rows = []
    for key, value in feats.items():
        row = fp["features"].get(key)
        if row:
            rows.append({"habit": key, "draft": round(value, 1), "author_mean": round(row["mean"], 1),
                         "author_range": [round(row["min"], 1), round(row["max"], 1)], "z": round(z_score(value, row), 2)})
    outside = [r for r in rows if abs(r["z"]) > 1.5 and not r["author_range"][0] <= r["draft"] <= r["author_range"][1]]
    phrases = []
    for number, line in enumerate(raw.splitlines(), 1):
        for name, rx in MACHINE_PHRASES.items():
            if name not in fp["author_uses"]:
                for m in re.finditer(rx, line, re.I if name[0].islower() else 0):
                    phrases.append({"line": number, "phrase": name, "text": m.group(0)[:80]})
    copied, size = [], 8
    for sample in fp.get("sample_files", []):
        if Path(sample).exists():
            shared = ngrams(words, size) & ngrams(features(Path(sample).read_text(encoding="utf-8"))[2], size)
            copied += [{"sample": Path(sample).name, "words": s} for s in sorted(shared)]
    fz = [abs(z_score(v, fp["function_words"][k])) for k, v in fwords.items()]
    return {"words": len(words), "from_notes": notes_wording(words, notes) if notes else [], "habit_distance": round(st.mean(min(abs(r["z"]), 4) for r in rows), 3),
            "function_word_distance": round(st.mean(min(z, 4) for z in fz), 3),
            "outside_range": sorted(outside, key=lambda r: -abs(r["z"])), "machine_phrases": phrases, "copied": copied}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    b.add_argument("samples", nargs="+")
    c = sub.add_parser("check")
    c.add_argument("--fingerprint", required=True)
    c.add_argument("--notes", help="file with the notes: lists wording that the draft only copied from them")
    c.add_argument("--json", action="store_true")
    c.add_argument("draft")
    a = ap.parse_args()
    if a.cmd == "build":
        fp = build(a.samples)
        Path(a.out).write_text(json.dumps(fp, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{fp['samples']} samples, {fp['words']} words -> {a.out}\n")
        for k, r in fp["features"].items():
            print(f"{k:46} mean {r['mean']:7.1f}   range {r['min']:.1f} to {r['max']:.1f}")
        return
    r = check(a.draft, json.loads(Path(a.fingerprint).read_text(encoding="utf-8")), a.notes)
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return
    print(f"{r['words']} words. Distance from author: habits {r['habit_distance']}, function words {r['function_word_distance']}"
          " (the author's own posts score about 0.8 on both)\n")
    print("Outside the author's range:")
    for x in r["outside_range"] or []:
        print(f"  {'HIGH' if x['z'] > 0 else 'LOW ':4} {x['habit']}: draft {x['draft']}, author {x['author_mean']}"
              f" (range {x['author_range'][0]} to {x['author_range'][1]})")
    print("  none" if not r["outside_range"] else "")
    print("Machine-typical phrases this author never uses:")
    for x in r["machine_phrases"]:
        print(f"  line {x['line']}: {x['phrase']}: \"{x['text']}\"")
    print("  none" if not r["machine_phrases"] else "")
    print("Word sequences copied from the samples:")
    for x in r["copied"]:
        print(f"  {x['sample']}: {x['words']}")
    if not r["copied"]:
        print("  none")
    if a.notes:
        rate = 1000 * len(r["from_notes"]) / max(r["words"], 1)
        print(f"\nWording taken from the notes ({len(r['from_notes'])} runs of 4+ words, {rate:.0f} per 1000 words):")
        for x in r["from_notes"]:
            print(f"  {x}")


if __name__ == "__main__":
    main()
