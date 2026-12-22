#!/usr/bin/env python3
"""Score how machine-like drafts are, compared with the author's own samples.

Uses only the Python standard library and makes no network calls. The model
(machine_model.json) is a linear classifier. It was trained on blog posts that people
wrote before 2020 and on posts that a language model wrote about the same facts.

  machine_score.py --samples samples/ draft1.md [draft2.md ...]

The output ranks the drafts and names the words that a draft uses more or less than
the author does. The score is a comparison with this author. It is not a proof that a
person or a machine wrote a text.
"""
import argparse
import json
import math
import re
import statistics as st
from collections import Counter
from pathlib import Path

TOKEN = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*|\d+|[^\w\s]")
MODEL = Path(__file__).with_name("machine_model.json")


def normalize(text):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("…", "..."), ("–", "—"), ("\ufe0f", "")):
        text = text.replace(a, b)
    text = re.sub(r"\A\s*#[^\n]*\n", "", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+|[*_#>`]", "", text)
    text = re.sub(r"\s--?\s", " — ", text).lower().replace("...", " … ")
    return [("0" if t.isdigit() else t) for t in TOKEN.findall(text)]


def segments(tokens, size=180):
    return [tokens[i:i + size] for i in range(0, max(1, len(tokens) - size // 2), size)]


def vector(tokens, model):
    counts = Counter()
    for n in (1, 2, 3):
        counts.update(" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1))
    v = {t: (1 + math.log(c)) * model["terms"][t][0] for t, c in counts.items() if t in model["terms"]}
    norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {t: x / norm for t, x in v.items()}


def score_tokens(tokens, model):
    v = vector(tokens, model)
    return model["intercept"] + sum(x * model["terms"][t][1] for t, x in v.items()), v


def score_text(text, model):
    segs = [score_tokens(s, model) for s in segments(normalize(text))]
    mean = Counter()
    for _, v in segs:
        for t, x in v.items():
            mean[t] += x / len(segs)
    return st.mean(s for s, _ in segs), mean


def rates(tokens):
    return {t: 1000 * c / max(len(tokens), 1) for t, c in Counter(tokens).items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True, help="folder with the author's samples")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("drafts", nargs="+")
    a = ap.parse_args()
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    own = [p.read_text(encoding="utf-8") for p in sorted(Path(a.samples).glob("*.md"))]
    scored = [score_text(t, model) for t in own]
    base = [s for s, _ in scored]
    mean, sd = st.mean(base), max(st.pstdev(base), 0.25)
    own_vec = Counter()
    for _, v in scored:
        for t, x in v.items():
            own_vec[t] += x / len(scored)
    own_rate = rates([t for text in own for t in normalize(text)])

    results = []
    for path in a.drafts:
        text = Path(path).read_text(encoding="utf-8")
        s, v = score_text(text, model)
        rate = rates(normalize(text))
        gap = {t: (v.get(t, 0) - own_vec.get(t, 0)) * model["terms"][t][1] for t in set(v) | set(own_vec)}
        top = [t for t, g in sorted(gap.items(), key=lambda x: -x[1]) if g > 0 and " " not in t]
        more = [t for t in top if rate.get(t, 0) > own_rate.get(t, 0)][:14]
        less = [t for t in top if rate.get(t, 0) < own_rate.get(t, 0)][:14]
        phrases = [t for t, g in sorted(gap.items(), key=lambda x: -x[1]) if " " in t and v.get(t, 0) > own_vec.get(t, 0) and g > 0][:12]
        blocks = [b for b in re.split(r"\n\s*\n", re.sub(r"\A\s*#[^\n]*\n", "", text)) if len(b.split()) >= 25]
        worst = sorted(((score_text(b, model)[0], " ".join(b.split()[:14])) for b in blocks), reverse=True)[:3]
        results.append({"draft": path, "z": round((s - mean) / sd, 2),
                        "too_much": [(t, round(rate[t], 1), round(own_rate.get(t, 0), 1)) for t in more],
                        "too_little": [(t, round(rate.get(t, 0), 1), round(own_rate[t], 1)) for t in less],
                        "phrases": phrases, "worst_paragraphs": [w for _, w in worst]})
    results.sort(key=lambda r: r["z"])
    if a.json:
        print(json.dumps(results, indent=1, ensure_ascii=False))
        return
    print("z = distance from the author's own samples (0 = typical for the author, above 2 = clearly more machine-like)\n")
    for r in results:
        print(f"{r['z']:+.2f}  {r['draft']}")
        print("   used more than the author (draft / author, per 1000 words): " + ", ".join(f"{t} {d}/{o}" for t, d, o in r["too_much"]))
        print("   used less than the author: " + ", ".join(f"{t} {d}/{o}" for t, d, o in r["too_little"]))
        print("   machine-leaning phrases: " + "; ".join(r["phrases"]))
        print("   most machine-like paragraphs: " + " | ".join(w + "..." for w in r["worst_paragraphs"]) + "\n")


if __name__ == "__main__":
    main()
