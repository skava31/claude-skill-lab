#!/usr/bin/env python3
"""Make blind copies of an A/B experiment's two builds, so the judge scores them without
knowing which one had the skill. Solo experiments don't need it.

Usage: python3 -I tools/blind.py <experiment-folder>

Copies the two arm folders (with-skill + without-skill, or arm-<a> + arm-<b>) to
<experiment>/blind/build-x and build-y in random order. It leaves out everything that names the
skill: its install (.claude, .claude-flow, .swarm, .agents, .codex, .mcp.json, CLAUDE.md,
AGENTS.md), RUN-SUMMARY.md, logs, caches and local settings. The answer goes in blind/.key, which
the judge must not open until the blind scores are written in judging.md.

Then it searches the copies for words that could still give the skill away (its name, the arm
names) and lists every hit, so the judge can note how blind the scoring really was.
"""

import random
import re
import shutil
import sys
from pathlib import Path

SKIP = {".claude", ".claude-flow", ".swarm", ".agents", ".codex", ".lab-cache", "node_modules",
        ".git", ".mcp.json", "CLAUDE.md", "AGENTS.md", "RUN-SUMMARY.md", ".DS_Store"}


def arms(exp: Path) -> list[Path]:
    pair = [exp / "with-skill", exp / "without-skill"]
    if all(p.is_dir() for p in pair):
        return pair
    found = sorted(p for p in exp.glob("arm-*") if p.is_dir())
    if len(found) == 2:
        return found
    sys.exit(f"{exp}: need with-skill/ + without-skill/ or exactly two arm-*/ folders")


def leak_words(exp: Path, pair: list[Path]) -> list[str]:
    words = set(exp.name.removesuffix("-experiment").split("-vs-"))
    words |= {p.name.removeprefix("arm-") for p in pair}
    return sorted(w for w in words if len(w) > 2)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    exp = Path(sys.argv[1]).resolve()
    pair = arms(exp)
    out = exp / "blind"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    order = pair[:]
    random.SystemRandom().shuffle(order)
    for label, src in zip(("build-x", "build-y"), order):
        shutil.copytree(src, out / label, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith((".bak", ".log")) or ".bak-" in n])
    (out / ".key").write_text("".join(f"{label} = {src.name}\n" for label, src in zip(("build-x", "build-y"), order)))

    pattern = re.compile("|".join(re.escape(w) for w in leak_words(exp, pair)), re.IGNORECASE)
    hits = []
    for f in sorted(out.rglob("*")):
        if f.is_file() and f.name != ".key":
            try:
                for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                    if pattern.search(line):
                        hits.append(f"{f.relative_to(out)}:{n}: {line.strip()[:100]}")
            except OSError:
                pass
    print(f"Blind copies written to {out}/build-x and build-y. The answer is in blind/.key: don't open it until the blind scores are written.")
    if hits:
        print(f"{len(hits)} line(s) could still give a build away. Note them in judging.md:")
        print("\n".join(hits[:40]) + ("\n..." if len(hits) > 40 else ""))
    else:
        print("No give-away words found in the copies.")


if __name__ == "__main__":
    main()
