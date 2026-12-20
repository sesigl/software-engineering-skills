#!/usr/bin/env python3
"""Check the memory folder of an external agent. The folder is data that agents read, so it must not
carry instructions for agents, secrets or personal data.

Usage: memory_check.py <folder> [--ext .md .csv]  (the folder comes first) [--allow-file config/channels.yaml] [--max-kb 200]

Fails on: a hidden file, a symbolic link, a file type outside the allow-list, a file over the size cap,
an agent rule file (CLAUDE.md, CLAUDE.local.md, AGENTS.md, SKILL.md, GEMINI.md, .cursorrules), a key pattern, an e-mail address or a
phone number. It cannot find a personal name: the writer leaves names out. Python 3 standard library only.
"""

import argparse
import pathlib
import re
import sys

RULE_FILES = {"claude.md", "claude.local.md", "agents.md", "skill.md", "gemini.md", ".cursorrules"}
PATTERNS = {
    "a key": re.compile(
        r"(?<![A-Za-z0-9])(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xai-[A-Za-z0-9]{16,}"
        r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|[sr]k_(?:live|test)_[A-Za-z0-9]{16,}|whsec_[A-Za-z0-9]{16,}"
        r"|xox[abposr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
    ),
    "an e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
}
DATE_TIME = re.compile(r"\b\d{1,4}[./-]\d{1,2}[./-]\d{1,4}(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?\b")
PHONE = re.compile(r"(?<![\w/.-])(?:\+|0)\d[\d ()/-]{6,}\d(?![\w/.-])")


def has_phone(line):
    """A phone number starts with + or 0 and has 9 to 15 digits; a date or a time such as 2026-12-16 or 01/02/2026 10:30 does not count."""
    line = DATE_TIME.sub(" ", line)
    return any(9 <= len(re.sub(r"\D", "", m.group())) <= 15 for m in PHONE.finditer(line))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    parser.add_argument("--ext", nargs="+", default=[".md", ".csv"])
    parser.add_argument("--allow-file", nargs="*", default=[], help="paths relative to the folder")
    parser.add_argument("--max-kb", type=int, default=200)
    args = parser.parse_args()

    root = pathlib.Path(args.folder)
    if not root.is_dir():
        print(f"SKIP memory-check: {root} does not exist yet")
        return
    allowed = {pathlib.PurePosixPath(p) for p in args.allow_file}
    problems = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.name.lower() in RULE_FILES:
            problems.append(f"{rel}: agent rule file; agents must not load instructions from memory")
            continue
        if path.name == ".gitkeep" and path.is_file() and path.stat().st_size == 0:
            continue
        if any(part.startswith(".") for part in rel.parts):
            problems.append(f"{rel}: hidden file or folder")
            continue
        if path.is_symlink():
            problems.append(f"{rel}: symbolic link")
            continue
        if path.is_dir():
            continue
        if path.suffix.lower() not in args.ext and pathlib.PurePosixPath(rel.as_posix()) not in allowed:
            problems.append(f"{rel}: file type not allowed (allowed: {' '.join(args.ext)})")
            continue
        if path.stat().st_size > args.max_kb * 1024:
            problems.append(f"{rel}: larger than {args.max_kb} KB")
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in PATTERNS.items():
                if pattern.search(line):
                    problems.append(f"{rel}:{number}: {label}")
            if has_phone(line):
                problems.append(f"{rel}:{number}: a phone number")
    if problems:
        print(f"FAIL memory-check: {root}")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    print(f"OK memory-check: {root}")


if __name__ == "__main__":
    main()
