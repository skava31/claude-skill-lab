#!/usr/bin/env python3
"""Rebuild the hub README's scoreboard, summary chart and results table from the lab's data.

Usage: python3 scripts/build_leaderboard.py [path/to/results.csv]
Reads results.csv (default ../results.csv, the local lab bench, then data/results.csv) and
data/skills.csv (one row per skill: skill, what_it_is, finding). Writes:
  - images/scoreboard-{light,dark}.svg       three number tiles + the win meter
  - images/quality-tokens-{light,dark}.svg   one dot per A/B skill: score change vs token use
  - the table between the LEADERBOARD markers in README.md
"""

import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hub_charts  # noqa: E402

HUB = Path(__file__).resolve().parent.parent
START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
GITHUB_USER = "skava31"
VERDICTS = {"skill helped": "helped", "skill hurt": "hurt", "no difference": "no difference"}
VERDICT_CELL = {"helped": "✅ Helped", "no difference": "➖ No difference", "hurt": "❌ Hurt"}
MAX_ROWS = 10


def find_csv() -> Path:
    candidates = ([Path(sys.argv[1])] if len(sys.argv) > 1
                  else [HUB.parent / "results.csv", HUB / "data" / "results.csv"])
    for p in candidates:
        if p.exists():
            return p
    sys.exit(f"results.csv not found (looked at: {', '.join(map(str, candidates))})")


def num(row: dict | None, field: str) -> float | None:
    try:
        return float((row or {}).get(field, "").strip())
    except ValueError:
        return None


def summarise(rows: list[dict], skills: dict[str, dict]) -> list[dict]:
    """One summary per experiment, newest first."""
    by_exp: dict[str, dict[str, dict]] = {}
    for r in rows:
        by_exp.setdefault(r["experiment"].strip(), {})[r["arm"].strip()] = r
    out = []
    for name, arms in by_exp.items():
        first = next(iter(arms.values()))
        skill = name.removesuffix("-experiment")
        info = skills.get(skill, {})
        w, wo = arms.get("with-skill"), arms.get("without-skill")
        s = dict(skill=skill, date=first.get("date", "").strip(),
                 category=(first.get("category") or "other").strip(),
                 what=info.get("what_it_is", "").strip(), finding=info.get("finding", "").strip(),
                 solo="solo" in arms, verdict=VERDICTS.get(first.get("verdict", "").strip().lower()),
                 delta=None, ratio=None,
                 human=" / ".join(filter(None, [(w or {}).get("human_rating", "").strip(),
                                                (wo or {}).get("human_rating", "").strip()])))
        a, b = num(w, "ai_rating"), num(wo, "ai_rating")
        ta, tb = num(w, "tokens_total"), num(wo, "tokens_total")
        if a is not None and b is not None:
            s["delta"] = a - b
        if ta and tb:
            s["ratio"] = ta / tb
        out.append(s)
    return sorted(out, key=lambda s: s["date"], reverse=True)


def stats(summaries: list[dict]) -> dict:
    compared = [s for s in summaries if not s["solo"] and s["verdict"]]
    counts = {k: sum(1 for s in compared if s["verdict"] == k) for k in ("helped", "no difference", "hurt")}
    ratios = [s["ratio"] for s in compared if s["ratio"]]
    typical = f"{statistics.median(ratios):.1f}x" if ratios else "–"
    return dict(tested=len(summaries), compared=len(compared), counts=counts, typical_tokens=typical)


def build_table(summaries: list[dict]) -> str:
    if not summaries:
        return "_No experiments published yet. The first one lands soon._"
    out = ["| Skill | What it is | Verdict | Judge score vs vanilla | Tokens vs vanilla | Biggest finding |",
           "|---|---|---|---|---|---|"]
    for s in summaries[:MAX_ROWS]:
        link = f"[{s['skill']}](https://github.com/{GITHUB_USER}/skill-lab-{s['skill']})"
        if s["solo"]:
            verdict, delta, ratio = "Solo test", "–", "–"
        else:
            verdict = VERDICT_CELL.get(s["verdict"], "Pending")
            delta = f"{s['delta']:+.1f}" if s["delta"] is not None else "–"
            ratio = f"{s['ratio']:.1f}x" if s["ratio"] else "–"
        if s["human"]:
            verdict += f"<br><sub>my call: {s['human']}</sub>"
        what = s["what"] + (f"<br><sub>{s['category'].replace('-', ' ')}</sub>" if s["category"] else "")
        out.append(f"| {link} | {what} | {verdict} | {delta} | {ratio} | {s['finding'] or '–'} |")
    if len(summaries) > MAX_ROWS:
        out.append("")
        out.append(f"Showing the latest {MAX_ROWS} of {len(summaries)}.")
    return "\n".join(out)


def main() -> None:
    with open(find_csv(), newline="") as f:
        rows = [r for r in csv.DictReader(f) if any(v.strip() for v in r.values())]
    skills_csv = HUB / "data" / "skills.csv"
    skills = {}
    if skills_csv.exists():
        with open(skills_csv, newline="") as f:
            skills = {r["skill"].strip(): r for r in csv.DictReader(f)}
    summaries = summarise(rows, skills)
    missing = [s["skill"] for s in summaries if not s["finding"]]
    if missing:
        print(f"warning: add a row to data/skills.csv for: {', '.join(missing)}")

    st = stats(summaries)
    points = [dict(skill=s["skill"], delta=s["delta"], ratio=s["ratio"], verdict=s["verdict"])
              for s in summaries if not s["solo"] and s["delta"] is not None and s["ratio"]]
    images = HUB / "images"
    images.mkdir(exist_ok=True)
    for name, theme in hub_charts.THEMES.items():
        (images / f"scoreboard-{name}.svg").write_text(hub_charts.scoreboard(st, theme))
        (images / f"quality-tokens-{name}.svg").write_text(hub_charts.quality_vs_tokens(points, theme))

    readme = HUB / "README.md"
    head, rest = readme.read_text().split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n\n{build_table(summaries)}\n\n{END}{tail}")
    print(f"Hub rebuilt: {st['tested']} skill(s), {len(rows)} result row(s).")


if __name__ == "__main__":
    main()
