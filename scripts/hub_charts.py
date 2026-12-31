"""SVG charts for the hub README: the scoreboard, the quality-vs-tokens chart and the hype meter.

Both come in light and dark versions, shown in the README with <picture> so GitHub picks the
reader's theme. Verdict colours are the status colours of the dataviz reference palette; every
mark also carries a text label, so colour is never the only cue.
"""

import math
from html import escape

THEMES = {
    "light": dict(t1="#191919", t2="#666666", grid="#d0d7de", tile="#f6f8fa", surf="#ffffff"),
    "dark": dict(t1="#efefef", t2="#9c9c9c", grid="#30363d", tile="#161b22", surf="#0d1117"),
}
VERDICT_COLOURS = {"helped": "#0aac23", "no difference": "#878787", "hurt": "#dc3c3d"}
PITCH_BUCKETS = ("lived up", "mixed", "hype")  # Real + Mostly real / Mixed / Mostly hype + Hype
PITCH_COLOURS = {"lived up": "#0aac23", "mixed": "#fbb315", "hype": "#dc3c3d"}
CLAIM_ORDER = ("held", "partly", "didnt", "out-of-scope")
CLAIM_COLOURS = {"held": "#0aac23", "partly": "#fbb315", "didnt": "#dc3c3d", "out-of-scope": "#878787"}
CLAIM_LABELS = {"held": "Held", "partly": "Partly", "didnt": "Didn't hold", "out-of-scope": "Out of scope"}
FONT = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'


def _svg(w, h, aria, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'{FONT} role="img" aria-label="{escape(aria)}">\n' + "\n".join(body) + "\n</svg>")


def _meter(body, y, counts, order, colours, t, W):
    """A stacked bar of counts with a 2px gap between segments, then a legend under it."""
    total, x = max(sum(counts.values()), 1), 0.0
    nonzero = [k for k in order if counts[k]]
    for k in nonzero:
        w = counts[k] / total * W - (2 if k != nonzero[-1] else 0)
        r = 4 if k in (nonzero[0], nonzero[-1]) else 0
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w, 4):.1f}" height="22" rx="{r}" fill="{colours[k]}"/>')
        x += w + 2
    if not nonzero:
        body.append(f'<rect x="0" y="{y}" width="{W}" height="22" rx="4" fill="{t["grid"]}"/>')
        body.append(f'<text x="{W/2}" y="{y+15}" font-size="12" text-anchor="middle" fill="{t["t2"]}">None yet</text>')
    lx = 0
    for k in order:
        label = f"{k[0].upper()}{k[1:]} {counts[k]}"
        body.append(f'<rect x="{lx}" y="{y+36}" width="10" height="10" rx="2" fill="{colours[k]}"/>')
        body.append(f'<text x="{lx+16}" y="{y+45}" font-size="12" fill="{t["t1"]}">{escape(label)}</text>')
        lx += 24 + 7 * len(label) + 20


def scoreboard(stats: dict, t: dict) -> str:
    """Three number tiles, the head-to-head win meter and the pitch meter (counts, not percentages)."""
    n, wins, pitch = stats["tested"], stats["counts"], stats["pitch"]
    tiles = [("Skills tested", str(n)),
             ("Beat vanilla", f"{wins['helped']} of {stats['compared']}"),
             ("Lived up to its pitch", f"{pitch['lived up']} of {stats['pitched']}"),
             ("Worth installing", f"{stats['worth']} of {stats['called']}")]
    W, H = 680, 252
    body = []
    for i, (label, value) in enumerate(tiles):
        x = i * 172
        body.append(f'<rect x="{x}" y="0" width="164" height="78" rx="8" fill="{t["tile"]}"/>')
        body.append(f'<text x="{x+16}" y="28" font-size="13" fill="{t["t2"]}">{escape(label)}</text>')
        body.append(f'<text x="{x+16}" y="62" font-size="26" font-weight="600" fill="{t["t1"]}">{escape(value)}</text>')
    body.append(f'<text x="0" y="112" font-size="13" fill="{t["t2"]}">Head-to-head: did the skill beat vanilla Claude Code?</text>')
    _meter(body, 122, wins, ("helped", "no difference", "hurt"), VERDICT_COLOURS, t, W)
    body.append(f'<text x="0" y="198" font-size="13" fill="{t["t2"]}">Pitch check: did the skill live up to its own README?</text>')
    _meter(body, 208, pitch, PITCH_BUCKETS, PITCH_COLOURS, t, W)
    aria = (f"{n} skills tested. Beat vanilla Claude Code in {wins['helped']} of {stats['compared']} head-to-head tests "
            f"(no difference {wins['no difference']}, hurt {wins['hurt']}). Lived up to its pitch in "
            f"{pitch['lived up']} of {stats['pitched']} (mixed {pitch['mixed']}, hype {pitch['hype']}). "
            f"Worth installing: {stats['worth']} of {stats['called']}.")
    return _svg(W, H + 20, aria, body)


def hype_meter(rows: list[dict], t: dict) -> str:
    """One stacked bar per skill: its claims split into held, partly, didn't hold and out of scope (one prompt can't show it)."""
    W, LW, RH = 680, 190, 40
    H = 40 + RH * max(len(rows), 1) + 24
    body = []
    lx = 0
    for k in CLAIM_ORDER:
        body.append(f'<rect x="{lx}" y="4" width="10" height="10" rx="2" fill="{CLAIM_COLOURS[k]}"/>')
        body.append(f'<text x="{lx+16}" y="13" font-size="12" fill="{t["t1"]}">{CLAIM_LABELS[k]}</text>')
        lx += 24 + 7 * len(CLAIM_LABELS[k]) + 20
    if not rows:
        body.append(f'<text x="0" y="60" font-size="13" fill="{t["t2"]}">None yet</text>')
    bw = W - LW
    for i, r in enumerate(rows):
        y = 40 + i * RH
        body.append(f'<text x="0" y="{y+12}" font-size="13" font-weight="600" fill="{t["t1"]}">{escape(r["skill"])}</text>')
        body.append(f'<text x="0" y="{y+27}" font-size="12" fill="{t["t2"]}">{escape(r["label"])}</text>')
        total, x = max(sum(r["counts"].values()), 1), float(LW)
        nonzero = [k for k in CLAIM_ORDER if r["counts"][k]]
        for k in nonzero:
            w = r["counts"][k] / total * bw - (2 if k != nonzero[-1] else 0)
            rad = 4 if k in (nonzero[0], nonzero[-1]) else 0
            body.append(f'<rect x="{x:.1f}" y="{y+4}" width="{max(w, 4):.1f}" height="22" rx="{rad}" fill="{CLAIM_COLOURS[k]}"/>')
            if w > 24:
                body.append(f'<text x="{x + w/2:.1f}" y="{y+19}" font-size="12" font-weight="600" text-anchor="middle" fill="#191919">{r["counts"][k]}</text>')
            x += w + 2
    body.append(f'<text x="0" y="{H-6}" font-size="11" fill="{t["t2"]}">Each bar is one skill\'s claims, quoted from its README. Numbers are claim counts.</text>')
    aria = "Claims per skill: " + "; ".join(
        f"{r['skill']} {r['label']}: " + ", ".join(f"{r['counts'][k]} {CLAIM_LABELS[k].lower()}" for k in CLAIM_ORDER) for r in rows)
    return _svg(W, H, aria, body)


def quality_vs_tokens(points: list[dict], t: dict) -> str:
    """One dot per skill: up = beat vanilla on the judge's score, right = more tokens (log scale)."""
    W, H, L, R, T, B = 680, 360, 70, 660, 16, 310
    XMIN, XMAX, YMAX = -2.0, 2.0, 3.0  # log2(token ratio) from 0.25x to 4x; score change +-3

    def px(ratio):
        v = min(max(math.log2(ratio), XMIN), XMAX)
        return L + (v - XMIN) / (XMAX - XMIN) * (R - L)

    def py(delta):
        v = min(max(delta, -YMAX), YMAX)
        return T + (YMAX - v) / (2 * YMAX) * (B - T)

    cx, cy = px(1), py(0)
    body = []
    for x0, y0, x1, y1, label, anchor, lx, ly in (
            (L, T, cx, cy, "Better and leaner", "start", L + 8, T + 18),
            (cx, T, R, cy, "Better but pricier", "end", R - 8, T + 18),
            (L, cy, cx, B, "Worse and leaner", "start", L + 8, B - 10),
            (cx, cy, R, B, "Worse and pricier", "end", R - 8, B - 10)):
        body.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" fill="{t["tile"]}" stroke="{t["grid"]}" stroke-width="1"/>')
        body.append(f'<text x="{lx}" y="{ly}" font-size="12" text-anchor="{anchor}" fill="{t["t2"]}">{label}</text>')
    body.append(f'<line x1="{L}" y1="{cy:.1f}" x2="{R}" y2="{cy:.1f}" stroke="{t["t2"]}" stroke-width="1"/>')
    body.append(f'<line x1="{cx:.1f}" y1="{T}" x2="{cx:.1f}" y2="{B}" stroke="{t["t2"]}" stroke-width="1" stroke-dasharray="3 3"/>')
    for ratio, lab in ((0.25, "0.25x"), (0.5, "0.5x"), (1, "1x"), (2, "2x"), (4, "4x")):
        body.append(f'<text x="{px(ratio):.1f}" y="{B+18}" font-size="11" text-anchor="middle" fill="{t["t2"]}">{lab}</text>')
    for d in (-2, 0, 2):
        label = f"{d:+d}" if d else "0"
        body.append(f'<text x="{L-8}" y="{py(d)+4:.1f}" font-size="11" text-anchor="end" fill="{t["t2"]}">{label}</text>')
    body.append(f'<text x="{(L+R)/2}" y="{H-8}" font-size="12" text-anchor="middle" fill="{t["t2"]}">Tokens used, compared with vanilla Claude Code</text>')
    body.append(f'<text x="14" y="{(T+B)/2}" font-size="12" text-anchor="middle" fill="{t["t2"]}" transform="rotate(-90 14 {(T+B)/2})">Judge score vs vanilla</text>')
    for p in points:
        x, y = px(p["ratio"]), py(p["delta"])
        c = VERDICT_COLOURS.get(p["verdict"], VERDICT_COLOURS["no difference"])
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{c}" stroke="{t["surf"]}" stroke-width="2"/>')
        anchor, dx = ("end", -12) if x > R - 120 else ("start", 12)
        body.append(f'<text x="{x+dx:.1f}" y="{y-2:.1f}" font-size="13" font-weight="600" text-anchor="{anchor}" fill="{t["t1"]}">{escape(p["skill"])}</text>')
        body.append(f'<text x="{x+dx:.1f}" y="{y+13:.1f}" font-size="11" text-anchor="{anchor}" fill="{t["t2"]}">{p["delta"]:+.1f}, {p["ratio"]:.1f}x tokens</text>')
    aria = "Judge score change vs token use, one dot per skill: " + "; ".join(
        f"{p['skill']} {p['delta']:+.1f} points at {p['ratio']:.1f}x tokens ({p['verdict']})" for p in points)
    return _svg(W, H, aria, body)
