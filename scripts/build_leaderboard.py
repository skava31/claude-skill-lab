#!/usr/bin/env python3
"""Rebuild the leaderboard table in README.md from the lab's results.csv.

Usage: python3 scripts/build_leaderboard.py [path/to/results.csv]
Defaults to ../results.csv (the local lab bench), then data/results.csv.
"""

import csv
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
GITHUB_USER = "skava31"


def find_csv() -> Path:
    candidates = (
        [Path(sys.argv[1])] if len(sys.argv) > 1
        else [HUB.parent / "results.csv", HUB / "data" / "results.csv"]
    )
    for p in candidates:
        if p.exists():
            return p
    sys.exit(f"results.csv not found (looked at: {', '.join(map(str, candidates))})")


def rating(row: dict, field: str) -> str:
    return (row or {}).get(field, "").strip() or "–"


def build_table(rows: list[dict]) -> str:
    experiments: dict[str, list[dict]] = {}
    for r in rows:
        experiments.setdefault(r["experiment"].strip(), []).append(r)

    if not experiments:
        return "_No experiments published yet — the first one lands soon._"

    # Group experiments by category so e.g. finance-trading skills read apart
    # from app-building ones.
    categories: dict[str, list[tuple[str, list[dict]]]] = {}
    for name, arm_rows in experiments.items():
        cat = (arm_rows[0].get("category") or "").strip() or "other"
        categories.setdefault(cat, []).append((name, arm_rows))

    out: list[str] = []
    for cat in sorted(categories):
        out.append(f"### {cat}")
        out.append("")
        out.append("| Date | Skill | AI: with / without | Human: with / without | Verdict | Repo |")
        out.append("|---|---|---|---|---|---|")
        for name, arm_rows in categories[cat]:
            by_arm = {r["arm"].strip(): r for r in arm_rows}
            first = arm_rows[0]
            if "solo" in by_arm:
                ai = f"{rating(by_arm['solo'], 'ai_rating')} (solo)"
                human = f"{rating(by_arm['solo'], 'human_rating')} (solo)"
            else:
                ai = f"{rating(by_arm.get('with-skill'), 'ai_rating')} / {rating(by_arm.get('without-skill'), 'ai_rating')}"
                human = f"{rating(by_arm.get('with-skill'), 'human_rating')} / {rating(by_arm.get('without-skill'), 'human_rating')}"
            skill = name.removesuffix("-experiment")
            repo = f"[skill-lab-{skill}](https://github.com/{GITHUB_USER}/skill-lab-{skill})"
            verdict = first.get("verdict", "").strip() or "pending"
            out.append(f"| {first.get('date','')} | **{skill}** | {ai} | {human} | {verdict} | {repo} |")
        out.append("")
    return "\n".join(out).rstrip()


def main() -> None:
    with open(find_csv(), newline="") as f:
        rows = [r for r in csv.DictReader(f) if any(v.strip() for v in r.values())]

    readme = HUB / "README.md"
    text = readme.read_text()
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{build_table(rows)}\n{END}{tail}")
    print(f"Leaderboard rebuilt: {len(rows)} result row(s).")


if __name__ == "__main__":
    main()
