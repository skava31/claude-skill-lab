#!/usr/bin/env python3
"""Rebuild the hub README's scoreboard, charts and both results tables from the lab's data.

Usage: python3 scripts/build_leaderboard.py [path/to/results.csv]
Reads results.csv (default ../results.csv, the local lab bench, then data/results.csv),
data/experiments.csv (one row per skill per experiment) and data/claims.csv (one row per claim).
Writes:
  - images/scoreboard-{light,dark}.svg       three tiles, the win meter and the pitch meter
  - images/quality-tokens-{light,dark}.svg   one dot per head-to-head vs vanilla
  - images/hype-meter-{light,dark}.svg       one bar per skill: its claims held, partly, ...
  - the tables between the HEAD2HEAD and PITCH markers in README.md
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hub_charts  # noqa: E402

HUB = Path(__file__).resolve().parent.parent
MARKERS = {"HEAD2HEAD": "head-to-head", "PITCH": "pitch"}
GITHUB_USER = "skava31"
VERDICTS = {"skill helped": "helped", "skill hurt": "hurt", "no difference": "no difference"}
VERDICT_CELL = {"helped": "✅ Helped", "no difference": "➖ No difference", "hurt": "❌ Hurt"}
CLAIM_ICON = {"held": "✅", "partly": "⚠️", "didnt": "❌", "out-of-scope": "➖"}
LEGACY_RESULTS = {"untested": "out-of-scope"}  # older claims.csv rows
CLAIM_SCORE = {"held": 1.0, "partly": 0.5, "didnt": 0.0}
LABELS = ((0.9, "Real"), (0.7, "Mostly real"), (0.4, "Mixed"), (0.2, "Mostly hype"), (0.0, "Hype"))
BUCKET = {"Real": "lived up", "Mostly real": "lived up", "Mixed": "mixed", "Mostly hype": "hype", "Hype": "hype"}
WORTH_CELL = {"install": "✅ Install it", "steal": "💡 Steal the habit", "skip": "⛔ Skip it"}
MAX_ROWS = 10


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)
                if any((v or "").strip() for v in r.values())]


def find_results() -> Path:
    candidates = ([Path(sys.argv[1])] if len(sys.argv) > 1
                  else [HUB.parent / "results.csv", HUB / "data" / "results.csv"])
    for p in candidates:
        if p.exists():
            return p
    sys.exit(f"results.csv not found (looked at: {', '.join(map(str, candidates))})")


def num(row: dict | None, field: str) -> float | None:
    try:
        return float((row or {}).get(field, ""))
    except ValueError:
        return None


def pitch_label(claims: list[dict]) -> tuple[str, dict]:
    """The rubric in docs/rubrics/claims.md: average over testable claims only."""
    counts = {k: sum(1 for c in claims if c["result"] == k) for k in hub_charts.CLAIM_ORDER}
    scores = [CLAIM_SCORE[c["result"]] for c in claims if c["result"] in CLAIM_SCORE]
    if len(scores) < 2:
        return "Not enough to tell", counts
    avg = sum(scores) / len(scores)
    return next(label for floor, label in LABELS if avg >= floor), counts


def link(e: dict) -> str:
    repo = e.get("repo") or f"skill-lab-{e['skill']}"
    return f"[{e['skill']}](https://github.com/{GITHUB_USER}/{repo})"


def build(results: list[dict], experiments: list[dict], claims: list[dict]):
    arms: dict[str, dict[str, dict]] = {}
    for r in results:
        arms.setdefault(r["experiment"], {})[r["arm"]] = r
    known = {e["experiment"] for e in experiments}
    missing = sorted(set(arms) - known)
    if missing:
        print(f"warning: add rows to data/experiments.csv for: {', '.join(missing)}")

    h2h, pitch = [], []
    for e in experiments:
        runs = arms.get(e["experiment"], {})
        first = next(iter(runs.values()), {})
        date, category = first.get("date", ""), first.get("category", "").replace("-", " ")
        if e["mode"] in ("ab-vanilla", "ab-skill"):
            mine = runs.get("with-skill") or runs.get(e["skill"])
            theirs = runs.get("without-skill") or runs.get(e.get("opponent", ""))
            a, b = num(mine, "ai_rating"), num(theirs, "ai_rating")
            ta, tb = num(mine, "tokens_total"), num(theirs, "tokens_total")
            raw = (mine or first).get("verdict", "").lower()
            if e["mode"] == "ab-vanilla":
                verdict = VERDICTS.get(raw)
            else:
                verdict = "won" if raw == f"{e['skill']} won".lower() else "tie" if raw == "tie" else "lost" if raw else None
            human = " / ".join(filter(None, [(mine or {}).get("human_rating", ""), (theirs or {}).get("human_rating", "")]))
            h2h.append(dict(e=e, date=date, category=category, verdict=verdict, human=human,
                            delta=(a - b) if a is not None and b is not None else None,
                            ratio=(ta / tb) if ta and tb else None))
        job = runs.get("solo") or runs.get("with-skill") or runs.get(e["skill"])
        mine_claims = [c for c in claims if c["experiment"] == e["experiment"] and c["skill"] == e["skill"]]
        label, counts = pitch_label(mine_claims) if mine_claims else ("Pending", {k: 0 for k in hub_charts.CLAIM_ORDER})
        pitch.append(dict(e=e, date=date, category=category, score=num(job, "ai_rating"), label=label,
                          counts=counts, after=any(c.get("preregistered") == "no" for c in mine_claims)))
    h2h.sort(key=lambda s: s["date"], reverse=True)
    pitch.sort(key=lambda s: s["date"], reverse=True)
    return h2h, pitch


def nb(text: str) -> str:
    """Keep a short cell on one line, so the long finding column takes the wrapping."""
    return text.replace(" ", "&nbsp;")


def h2h_table(rows: list[dict]) -> str:
    if not rows:
        return "_None yet._"
    out = ["| Skill | Against | Verdict | Score | Tokens | My call | Biggest finding |",
           "|---|---|---|:-:|:-:|:-:|---|"]
    for s in rows[:MAX_ROWS]:
        e = s["e"]
        against = "vanilla" if e["mode"] == "ab-vanilla" else e.get("opponent", "–")
        if e["mode"] == "ab-vanilla":
            verdict = VERDICT_CELL.get(s["verdict"], "Pending")
        else:
            verdict = {"won": "🏆 Won", "tie": "➖ Tie", "lost": "Lost"}.get(s["verdict"], "Pending")
        delta = f"{s['delta']:+.1f}" if s["delta"] is not None else "–"
        ratio = f"{s['ratio']:.1f}x" if s["ratio"] else "–"
        out.append(f"| {link(e)} | {nb(against)} | {nb(verdict)} | {delta} | {ratio} | {nb(s['human'] or '–')} | {e.get('finding') or '–'} |")
    if len(rows) > MAX_ROWS:
        out += ["", f"Showing the latest {MAX_ROWS} of {len(rows)}."]
    return "\n".join(out)


def pitch_table(rows: list[dict]) -> str:
    if not rows:
        return "_None yet._"
    out = ["| Skill | Score | Claims held | Pitch | Worth it? | Footprint | Biggest finding |",
           "|---|:-:|:-:|---|---|---|---|"]
    notes = False
    for s in rows[:MAX_ROWS]:
        e, c = s["e"], s["counts"]
        testable = c["held"] + c["partly"] + c["didnt"]
        held = nb(f"{c['held']} of {testable}") if testable else "–"
        score = f"{s['score']:.1f}" if s["score"] is not None else "–"
        label = nb(s["label"]) + ("\\*" if s["after"] else "")
        notes = notes or s["after"]
        files, writes = e.get("files_added", ""), e.get("global_writes", "")
        foot = f"{files} files,<br>{writes} global writes" if files else "–"
        stars = f"&nbsp;<sub>{nb(e['stars_at_test'] + ' ⭐')}</sub>" if e.get("stars_at_test") else ""
        out.append(f"| {link(e)}{stars} | {score} | {held} | {label} | "
                   f"{WORTH_CELL.get(e.get('worth_it', ''), 'Pending')} | {foot} | {e.get('pitch_finding') or '–'} |")
    if notes:
        out += ["", "<sub>\\* Claims checked after the run, not written down before it.</sub>"]
    if len(rows) > MAX_ROWS:
        out += ["", f"Showing the latest {MAX_ROWS} of {len(rows)}."]
    return "\n".join(out)


def main() -> None:
    results = read_csv(find_results())
    experiments = read_csv(HUB / "data" / "experiments.csv")
    claims = read_csv(HUB / "data" / "claims.csv")
    for c in claims:
        c["result"] = LEGACY_RESULTS.get(c["result"], c["result"])
    h2h, pitch = build(results, experiments, claims)

    vanilla = [s for s in h2h if s["e"]["mode"] == "ab-vanilla" and s["verdict"]]
    pitched = [s for s in pitch if s["label"] in BUCKET]
    stats = dict(tested=len({e["skill"] for e in experiments}), compared=len(vanilla),
                 counts={k: sum(1 for s in vanilla if s["verdict"] == k) for k in ("helped", "no difference", "hurt")},
                 pitched=len(pitched),
                 pitch={k: sum(1 for s in pitched if BUCKET[s["label"]] == k) for k in hub_charts.PITCH_BUCKETS},
                 worth=sum(1 for e in experiments if e.get("worth_it") == "install"),
                 called=sum(1 for e in experiments if e.get("worth_it") in WORTH_CELL))
    points = [dict(skill=s["e"]["skill"], delta=s["delta"], ratio=s["ratio"], verdict=s["verdict"])
              for s in vanilla if s["delta"] is not None and s["ratio"]]
    meter = [dict(skill=s["e"]["skill"], label=s["label"], counts=s["counts"]) for s in pitch if sum(s["counts"].values())]

    images = HUB / "images"
    images.mkdir(exist_ok=True)
    for name, theme in hub_charts.THEMES.items():
        (images / f"scoreboard-{name}.svg").write_text(hub_charts.scoreboard(stats, theme))
        (images / f"quality-tokens-{name}.svg").write_text(hub_charts.quality_vs_tokens(points, theme))
        (images / f"hype-meter-{name}.svg").write_text(hub_charts.hype_meter(meter, theme))

    readme = HUB / "README.md"
    text = readme.read_text()
    for marker, table in (("HEAD2HEAD", h2h_table(h2h)), ("PITCH", pitch_table(pitch))):
        start, end = f"<!-- {marker}:START -->", f"<!-- {marker}:END -->"
        head, rest = text.split(start, 1)
        _, tail = rest.split(end, 1)
        text = f"{head}{start}\n\n{table}\n\n{end}{tail}"
    readme.write_text(text)
    print(f"Hub rebuilt: {stats['tested']} skill(s), {len(h2h)} head-to-head, {len(pitch)} pitch check(s), "
          f"{len(claims)} claim(s).")


if __name__ == "__main__":
    main()
