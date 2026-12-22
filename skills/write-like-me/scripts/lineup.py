#!/usr/bin/env python3
"""Hide a draft between real samples, so that a fresh reader can try to find it.

  lineup.py --samples samples/ --out lineup/ draft.md

Writes A.md to D.md (three random samples and the draft, with the same quote style)
to the output folder, and prints the letter of the draft. Do not show that letter to
the reader. Uses only the Python standard library.
"""
import argparse
import random
import re
from pathlib import Path


def same_typography(text):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("…", "..."), ("\ufe0f", "")):
        text = text.replace(a, b)
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+\n", "\n", text)).strip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("draft")
    a = ap.parse_args()
    size = len(Path(a.draft).read_text(encoding="utf-8").split())
    # Prefer samples of a similar length, because length must not give the draft away.
    pool = sorted(Path(a.samples).glob("*.md"), key=lambda p: abs(len(p.read_text(encoding="utf-8").split()) - size))
    texts = [(p, False) for p in random.sample(pool[:6], min(3, len(pool)))] + [(Path(a.draft), True)]
    random.shuffle(texts)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for letter, (path, is_draft) in zip("ABCD", texts):
        (out / f"{letter}.md").write_text(same_typography(path.read_text(encoding="utf-8")), encoding="utf-8")
        if is_draft:
            print(f"The draft is {letter}. Keep this from the reader.")


if __name__ == "__main__":
    main()
