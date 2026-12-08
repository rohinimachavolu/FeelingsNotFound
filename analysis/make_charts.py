"""Charts for the 'Changing How Setbacks Feel' survey results.

    python3 analysis/make_charts.py path/to/long.csv

Reads the admin page's Long-format export (one row per participant x message style) and writes ten PNGs
to a "charts" folder next to the CSV (outside the repo, so results are never committed). Participants who failed the attention check (M_ATTN != 3) are excluded.
With this sample size the charts are descriptive: they show patterns, not statistical tests.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

OUT = Path("charts")  # set in main(): <folder of the CSV>/charts

# ---- styling (reference palette; validated for adjacent order) -------------------------------
SURFACE, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
STYLES = ["NEUTRAL", "STRICT", "GENERIC_ENCOURAGING", "APPRAISAL_TAILORED"]  # fixed order everywhere
NAMES = {"NEUTRAL": "Neutral", "STRICT": "Strict", "GENERIC_ENCOURAGING": "Generic\nencouraging",
         "APPRAISAL_TAILORED": "Tailored"}
FLAT = {k: v.replace("\n", " ") for k, v in NAMES.items()}
COLOR = {"NEUTRAL": "#2a78d6", "STRICT": "#eb6834", "GENERIC_ENCOURAGING": "#1baf7a", "APPRAISAL_TAILORED": "#eda100"}
RANK_RAMP = {1: "#104281", 2: "#256abf", 3: "#5598e7", 4: "#86b6ef"}  # ordinal, validated
RANK_TEXT = {1: "#ffffff", 2: "#ffffff", 3: "#ffffff", 4: INK}

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "sans-serif"], "font.size": 11,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.linewidth": 1, "axes.labelcolor": INK2, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 1, "grid.linestyle": "-", "axes.axisbelow": True, "axes.titlesize": 12,
    "axes.titleweight": "semibold", "axes.titlelocation": "left", "legend.frameon": False,
})


def num(v):
    return None if v in ("", None) else float(v)


def load(path: Path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    people = {}
    for r in rows:
        people.setdefault(r["participant_id"], r)
    failed = sorted((p for p, r in people.items() if r["flag_attention_fail"] == "1"), key=int)
    kept = [r for r in rows if r["participant_id"] not in failed]
    return rows, kept, failed


def by_style(rows, col):
    out = defaultdict(dict)
    for r in rows:
        v = num(r[col])
        if v is not None:
            out[r["condition"]][r["participant_id"]] = v
    return out


def title(fig, main, sub):
    fig.text(0.012, 0.975, main, fontsize=15, fontweight="semibold", va="top", color=INK)
    fig.text(0.012, 0.925, sub, fontsize=10.5, va="top", color=INK2)


def save(fig, name):
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print("wrote", OUT / name)


def paired_strip(rows, col, ylim, ylabel, fname, main, sub, ticks=None, zero=False):
    """Each person = gray line across the four styles; colored dots; black bar = mean."""
    data = by_style(rows, col)
    fig, ax = plt.subplots(figsize=(8, 5.6))
    fig.subplots_adjust(top=0.8, bottom=0.14, left=0.1, right=0.97)
    title(fig, main, sub)
    pids = sorted({p for s in STYLES for p in data[s]}, key=int)
    xs = range(len(STYLES))
    for p in pids:  # spaghetti lines, very recessive
        ys = [data[s].get(p) for s in STYLES]
        ax.plot(xs, ys, color=MUTED, alpha=0.35, lw=1, zorder=1)
    for i, s in enumerate(STYLES):
        vals = [data[s][p] for p in pids if p in data[s]]
        counts = Counter(vals)
        seen = Counter()
        for v in vals:  # small horizontal offset for tied values so every person is visible
            k = seen[v]
            seen[v] += 1
            off = (k - (counts[v] - 1) / 2) * 0.07
            ax.scatter(i + off, v, s=64, color=COLOR[s], edgecolor=SURFACE, linewidth=2, zorder=3)
        m = mean(vals)
        ax.plot([i - 0.26, i + 0.26], [m, m], color=INK, lw=2.5, solid_capstyle="round", zorder=4)
        ax.text(i + 0.3, m, f"{m:.1f}" if abs(m) < 100 else f"{m:.0f}", va="center", fontsize=11,
                fontweight="semibold", color=INK)
    if zero:
        ax.axhline(0, color=INK2, lw=1, zorder=2)
    ax.set_xticks(list(xs), [NAMES[s] for s in STYLES])
    ax.tick_params(axis="x", length=0, labelsize=11.5, labelcolor=INK)
    ax.set_xlim(-0.6, len(STYLES) - 0.3)
    ax.set_ylim(*ylim)
    if ticks:
        ax.set_yticks(ticks)
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)
    ax.legend(handles=[Line2D([], [], color=INK, lw=2.5, label="Average"),
                       Line2D([], [], color=MUTED, alpha=0.6, lw=1, label="One participant")],
              loc="upper left", bbox_to_anchor=(0, 1.02), ncol=2, fontsize=10, labelcolor=INK2)
    save(fig, fname)


def appraisal_change(rows, n, fname):
    dims = [("CHG_STAB", "Expects it to keep happening", "down"), ("CHG_CTRL", "Feels in control", "up"),
            ("CHG_BLAME", "Blames who they are", "down"), ("CHG_COPE", "Knows how to recover", "up"),
            ("CHG_GLOB", "Feels they're failing overall", "down"), ("CHG_SHAME", "Shame (bad/weak person)", "down"),
            ("CHG_GUILT", "Guilt (regret the action)", "up"), ("CHG_MOT", "Motivation", "up")]
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.6), sharey=True)
    fig.subplots_adjust(top=0.78, bottom=0.08, left=0.12, right=0.98, hspace=0.5, wspace=0.12)
    title(fig, "How each message changed the way people saw their setback",
          f"Average change from before the messages to after each one (1–7 scale), n = {n}. "
          "Arrow = the helpful direction.")
    for ax, (col, label, good) in zip(axes.flat, dims):
        d = by_style(rows, col)
        means = [mean(d[s].values()) for s in STYLES]
        ys = range(len(STYLES))
        ax.barh(list(ys), means, height=0.55, color=[COLOR[s] for s in STYLES], zorder=2)
        ax.axvline(0, color=INK2, lw=1, zorder=3)
        for y, m in zip(ys, means):
            ax.text(m + (0.12 if m >= 0 else -0.12), y, f"{m:+.1f}", va="center",
                    ha="left" if m >= 0 else "right", fontsize=9.5, color=INK)
        arrow = "↑ helpful" if good == "up" else "↓ helpful"
        ax.set_title(f"{label}\n", fontsize=11)
        ax.text(0, 1.04, arrow, transform=ax.transAxes, fontsize=9.5, color=MUTED)
        ax.set_xlim(-3.6, 3.6)
        ax.set_xticks([-3, 0, 3])
        ax.grid(axis="y", visible=False)
        ax.set_yticks(list(ys), [NAMES[s] for s in STYLES])
        ax.tick_params(axis="y", length=0, labelcolor=INK)
    axes[0, 0].invert_yaxis()  # shared y: invert once so Neutral is on top, as in the other charts
    save(fig, fname)


def perception(rows, n, fname):
    items = [("F_TAIL1", "Responded to how I see my setback"), ("F_WARM1", "Felt warm and understanding"),
             ("F_HELP1", "Was helpful"), ("F_JUDG1", "Felt judgmental"), ("F_HOLL1", "Felt hollow / too soft")]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    fig.subplots_adjust(top=0.76, bottom=0.12, left=0.3, right=0.97)
    title(fig, "How each message came across",
          f"Average agreement, 1 = strongly disagree, 7 = strongly agree, n = {n}. "
          "For the bottom two, lower is better.")
    offsets = {s: (i - 1.5) * 0.15 for i, s in enumerate(STYLES)}
    for y, (col, label) in enumerate(items):
        d = by_style(rows, col)
        ms = {s: mean(d[s].values()) for s in STYLES}
        for s in STYLES:
            ax.scatter(ms[s], y + offsets[s], s=80, color=COLOR[s], edgecolor=SURFACE, linewidth=2, zorder=3)
    ax.axhline(2.5, color=AXIS, lw=1)
    ax.set_yticks(range(len(items)), [lbl for _, lbl in items])
    ax.tick_params(axis="y", length=0, labelcolor=INK, labelsize=11)
    ax.invert_yaxis()
    ax.set_xlim(1, 7)
    ax.set_xticks(range(1, 8))
    ax.set_xlabel("Average rating")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=9, color=COLOR[s], label=FLAT[s]) for s in STYLES],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, fontsize=10.5, labelcolor=INK2,
              handletextpad=0.3, columnspacing=1.4)
    save(fig, fname)


def ranking(rows, n, fname):
    d = by_style(rows, "Z_RANK")
    fig, ax = plt.subplots(figsize=(10, 4.6))
    fig.subplots_adjust(top=0.72, bottom=0.14, left=0.17, right=0.97)
    title(fig, "Which message people ranked first",
          f"Number of participants giving each rank (1 = most likely to keep me going), n = {n}")
    gap = 0.06  # surface gap between segments
    for y, s in enumerate(STYLES):
        c = Counter(int(v) for v in d[s].values())
        left = 0
        for rk in (1, 2, 3, 4):
            w = c.get(rk, 0)
            if w:
                ax.barh(y, w - gap, left=left + gap / 2, height=0.55, color=RANK_RAMP[rk], zorder=2)
                ax.text(left + w / 2, y, str(w), ha="center", va="center", fontsize=11, fontweight="semibold",
                        color=RANK_TEXT[rk], zorder=3)
            left += w
    ax.set_yticks(range(len(STYLES)), [FLAT[s] for s in STYLES])
    ax.tick_params(axis="y", length=0, labelcolor=INK, labelsize=11.5)
    ax.invert_yaxis()
    ax.set_xlim(0, n)
    ax.set_xticks(range(0, n + 1))
    ax.set_xlabel("Participants")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(color=RANK_RAMP[r], label=["Ranked 1st", "2nd", "3rd", "4th (last)"][r - 1])
                       for r in (1, 2, 3, 4)], loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4,
              fontsize=10.5, labelcolor=INK2)
    save(fig, fname)


def order_effect(rows, n, fname):
    pos = defaultdict(list)
    for r in rows:
        pos[int(r["order_position"])].append(num(r["F_MOT1"]))
    fig, ax = plt.subplots(figsize=(7.5, 5))
    fig.subplots_adjust(top=0.78, bottom=0.14, left=0.12, right=0.95)
    title(fig, "Does the order messages were shown in matter?",
          f"Motivation after each message by the position it was shown in (all styles), n = {n}")
    xs = [1, 2, 3, 4]
    ms = [mean(pos[x]) for x in xs]
    for x in xs:
        c = Counter(pos[x])
        seen = Counter()
        for v in pos[x]:
            k = seen[v]
            seen[v] += 1
            ax.scatter(x + (k - (c[v] - 1) / 2) * 0.05, v, s=30, color=MUTED, alpha=0.5, zorder=2, linewidth=0)
    ax.plot(xs, ms, color="#2a78d6", lw=2, zorder=3, solid_capstyle="round")
    ax.scatter(xs, ms, s=72, color="#2a78d6", edgecolor=SURFACE, linewidth=2, zorder=4)
    for x, m in zip(xs, ms):
        ax.text(x, m + 0.35, f"{m:.1f}", ha="center", fontsize=10.5, fontweight="semibold")
    ax.set_xticks(xs, ["1st", "2nd", "3rd", "4th"])
    ax.set_xlabel("Position the message was shown in")
    ax.set_ylabel("Motivated to keep going (1–7)")
    ax.set_ylim(0.5, 7.8)
    ax.set_yticks(range(1, 8))
    ax.grid(axis="x", visible=False)
    save(fig, fname)


# ---- hypothesis charts (H1-H3 from the proposal deck) -----------------------------------------
MARKER = {"NEUTRAL": "o", "STRICT": "s", "GENERIC_ENCOURAGING": "^", "APPRAISAL_TAILORED": "D"}
HELPFUL = {"STAB": -1, "CTRL": 1, "BLAME": -1, "COPE": 1, "GLOB": -1}  # sign that counts as improvement


def appraisal_improvement(r):
    """Mean helpful change across the five appraisals (positive = saw the setback in a healthier way)."""
    return mean(sign * float(r[f"CHG_{d}1"]) for d, sign in HELPFUL.items())


def per_person(rows, style, col):
    return {r["participant_id"]: float(r[col]) for r in rows if r["condition"] == style and r[col] != ""}


def h1_encouraging(rows, n, fname):
    pids = sorted({r["participant_id"] for r in rows}, key=int)
    g = {s: per_person(rows, s, "F_MOT1") for s in STYLES}
    non = [mean([g["NEUTRAL"][p], g["STRICT"][p]]) for p in pids]
    enc = [mean([g["GENERIC_ENCOURAGING"][p], g["APPRAISAL_TAILORED"][p]]) for p in pids]
    up = sum(e > o for e, o in zip(enc, non))
    down = sum(e < o for e, o in zip(enc, non))
    fig, ax = plt.subplots(figsize=(7, 5.6))
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.13, right=0.9)
    title(fig, "H1: Encouraging vs. not encouraging",
          f"Motivation after the message (1–7). Each person's average of the two styles in each group, n = {n}")
    for o, e in zip(non, enc):
        ax.plot([0, 1], [o, e], color=MUTED, alpha=0.45, lw=1, zorder=1)
    for x, vals, col in ((0, non, "#898781"), (1, enc, "#2a78d6")):
        c, seen = Counter(vals), Counter()
        for v in vals:
            k = seen[v]
            seen[v] += 1
            ax.scatter(x + (k - (c[v] - 1) / 2) * 0.05, v, s=64, color=col, edgecolor=SURFACE, linewidth=2, zorder=3)
        m = mean(vals)
        ax.plot([x - 0.18, x + 0.18], [m, m], color=INK, lw=2.5, solid_capstyle="round", zorder=4)
        ax.text(x + 0.22, m, f"{m:.1f}", va="center", fontsize=11.5, fontweight="semibold")
    ax.set_xticks([0, 1], ["Neutral + Strict", "Generic + Tailored\n(encouraging)"])
    ax.tick_params(axis="x", length=0, labelsize=11.5, labelcolor=INK)
    ax.set_xlim(-0.4, 1.5)
    ax.set_ylim(0.5, 7.5)
    ax.set_yticks(range(1, 8))
    ax.set_ylabel("Motivated to keep going (1–7)")
    ax.grid(axis="x", visible=False)
    ax.text(1.0, 0.02, f"Encouraging higher for {up} people, lower for {down}, tied for {n - up - down}",
            transform=ax.transAxes, ha="right", fontsize=10, color=INK2)
    save(fig, fname)


def h2_tailored_minus_generic(rows, n, fname):
    pids = sorted({r["participant_id"] for r in rows}, key=int)
    panels = [("F_MOT1", "Motivation (1–7 points)", 7), ("F_INTENT", "Likelihood of next action (percentage points)", 100)]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), sharey=True)
    fig.subplots_adjust(top=0.74, bottom=0.13, left=0.1, right=0.97, wspace=0.12)
    title(fig, "H2: Did the tailored message beat the generic one?",
          f"Tailored minus Generic encouraging, one row per person, n = {n}. "
          "Right of 0 = tailored scored higher.")
    for ax, (col, label, lim) in zip(axes, panels):
        t, g = per_person(rows, "APPRAISAL_TAILORED", col), per_person(rows, "GENERIC_ENCOURAGING", col)
        diffs = sorted((t[p] - g[p] for p in pids), reverse=True)
        for y, d in enumerate(diffs):
            style = "APPRAISAL_TAILORED" if d > 0 else "GENERIC_ENCOURAGING" if d < 0 else None
            ax.plot([0, d], [y, y], color=AXIS, lw=2, zorder=1, solid_capstyle="round")
            ax.scatter(d, y, s=72, color=COLOR[style] if style else MUTED, edgecolor=SURFACE, linewidth=2, zorder=3,
                       marker=MARKER[style] if style else "o")
            if d:
                ax.text(d + (0.03 if d > 0 else -0.03) * lim, y, f"{d:+.0f}", va="center",
                        ha="left" if d > 0 else "right", fontsize=10)
        ax.axvline(0, color=INK2, lw=1, zorder=2)
        ax.set_xlim(-lim * 0.9, lim * 0.9)
        ax.set_title(label, fontsize=11.5)
        ax.grid(axis="y", visible=False)
        ax.set_yticks(range(len(diffs)), [f"Person {i + 1}" for i in range(len(diffs))])
        ax.tick_params(axis="y", length=0)
        ax.invert_yaxis() if ax is axes[0] else None
        m = mean(diffs)
        ax.text(1.0, -0.12, f"Average {m:+.1f}", transform=ax.transAxes, ha="right", fontsize=10, color=INK2)
    axes[0].legend(handles=[Line2D([], [], marker=MARKER["APPRAISAL_TAILORED"], ls="", ms=8, color=COLOR["APPRAISAL_TAILORED"],
                                   label="Tailored higher"),
                            Line2D([], [], marker=MARKER["GENERIC_ENCOURAGING"], ls="", ms=8, color=COLOR["GENERIC_ENCOURAGING"],
                                   label="Generic higher"),
                            Line2D([], [], marker="o", ls="", ms=8, color=MUTED, label="Tie")],
                   loc="lower left", bbox_to_anchor=(0, 1.08), ncol=3, fontsize=10, labelcolor=INK2)
    save(fig, fname)


def h3_mechanism(rows, n, fname):
    import numpy as np

    x = np.array([appraisal_improvement(r) for r in rows])
    y = np.array([float(r["CHG_MOT1"]) for r in rows])
    r_all = np.corrcoef(x, y)[0, 1]
    pm = defaultdict(list)
    for r, xi, yi in zip(rows, x, y):
        pm[r["participant_id"]].append((xi, yi))
    xw = np.array([xi - mean(a for a, _ in pm[r["participant_id"]]) for r, xi in zip(rows, x)])
    yw = np.array([yi - mean(b for _, b in pm[r["participant_id"]]) for r, yi in zip(rows, y)])
    r_within = np.corrcoef(xw, yw)[0, 1]
    fig, ax = plt.subplots(figsize=(9, 6.4))
    fig.subplots_adjust(top=0.76, bottom=0.12, left=0.11, right=0.97)
    title(fig, "H3: When a message improved how people saw the setback, motivation rose too",
          f"One point per person per message (n = {n} people, {len(rows)} messages). "
          f"Correlation r = {r_all:.2f} overall, {r_within:.2f} within the same person.\n"
          "Line = best-fit trend. Points are spread slightly so overlapping ones show.")
    slope, icpt = np.polyfit(x, y, 1)
    xs = np.array([x.min() - 0.2, x.max() + 0.2])
    ax.plot(xs, slope * xs + icpt, color=INK2, lw=1.5, zorder=2)
    rng = np.random.default_rng(0)
    for s in STYLES:
        idx = [i for i, r in enumerate(rows) if r["condition"] == s]
        ax.scatter(x[idx] + rng.uniform(-0.05, 0.05, len(idx)), y[idx] + rng.uniform(-0.12, 0.12, len(idx)),
                   s=70, marker=MARKER[s], color=COLOR[s], edgecolor=SURFACE, linewidth=1.5, zorder=3, label=FLAT[s])
    ax.axhline(0, color=AXIS, lw=1, zorder=1)
    ax.axvline(0, color=AXIS, lw=1, zorder=1)
    ax.set_xlabel("Appraisal improvement after the message (average helpful change across 5 appraisals)")
    ax.set_ylabel("Change in motivation (after − before)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, fontsize=10, labelcolor=INK2, handletextpad=0.3)
    save(fig, fname)


def backfire(rows, n, fname):
    fig, ax = plt.subplots(figsize=(8, 6.4))
    fig.subplots_adjust(top=0.8, bottom=0.12, left=0.12, right=0.95)
    title(fig, "Backfire check: judgmental vs. too soft",
          f"Average rating for each style (1–7), n = {n}. Bottom-left is best: neither judgmental nor hollow.")
    ax.axvline(4, color=AXIS, lw=1)
    ax.axhline(4, color=AXIS, lw=1)
    placed = []
    for s in STYLES:
        jx = mean(per_person(rows, s, "F_JUDG1").values())
        hy = mean(per_person(rows, s, "F_HOLL1").values())
        ax.scatter(jx, hy, s=150, marker=MARKER[s], color=COLOR[s], edgecolor=SURFACE, linewidth=2, zorder=3)
        placed.append((s, jx, hy))
    # Label offsets: points that sit close together get labels pushed above / below instead of to the right.
    for s, jx, hy in placed:
        near = [o for o in placed if o[0] != s and abs(o[1] - jx) < 0.6 and abs(o[2] - hy) < 0.6]
        if near:
            above = hy >= max(o[2] for o in near)
            off, va = ((14, 14), "bottom") if above else ((14, -14), "top")
        else:
            off, va = (14, 0), "center"
        ax.annotate(f"{FLAT[s]} ({jx:.1f}, {hy:.1f})", (jx, hy), xytext=off, textcoords="offset points",
                    va=va, fontsize=10.5, color=INK)
    ax.text(6.9, 6.9, "Harsh and empty", ha="right", va="top", fontsize=10, color=MUTED)
    ax.text(1.1, 6.9, "Too soft / hollow", ha="left", va="top", fontsize=10, color=MUTED)
    ax.text(6.9, 1.1, "Too judgmental", ha="right", va="bottom", fontsize=10, color=MUTED)
    ax.text(1.1, 1.1, "Lands well", ha="left", va="bottom", fontsize=10, color=MUTED)
    ax.set_xlim(1, 7)
    ax.set_ylim(1, 7)
    ax.set_xticks(range(1, 8))
    ax.set_yticks(range(1, 8))
    ax.set_xlabel("\"This message felt judgmental\"")
    ax.set_ylabel("\"This message felt hollow or too soft\"")
    save(fig, fname)


def main():
    global OUT
    if len(sys.argv) != 2:
        sys.exit("usage: python3 analysis/make_charts.py path/to/long.csv")
    path = Path(sys.argv[1]).expanduser().resolve()
    OUT = path.parent / "charts"
    OUT.mkdir(exist_ok=True)
    all_rows, rows, failed = load(path)
    n_all = len({r["participant_id"] for r in all_rows})
    n = len({r["participant_id"] for r in rows})
    print(f"{n_all} participants in file; excluded {len(failed)} who failed the attention check "
          f"(participant ids {', '.join(failed)}); charting n = {n}")
    paired_strip(rows, "F_MOT1", (0.5, 7.5), "Agreement (1–7)", "01_motivation_by_style.png",
                 "Motivation after each message style",
                 f"\"This message makes me motivated to keep working on my goal\" (1 = strongly disagree, "
                 f"7 = strongly agree), n = {n}", ticks=range(1, 8))
    paired_strip(rows, "CHG_INTENT", (-105, 60), "Change in likelihood (percentage points)",
                 "02_intent_change_by_style.png", "Change in plans to do the next healthy action",
                 f"Likelihood of doing the next planned healthy action in 48 h: after the message minus before "
                 f"(0 = no change), n = {n}", zero=True)
    appraisal_change(rows, n, "03_appraisal_change_by_style.png")
    perception(rows, n, "04_how_messages_came_across.png")
    ranking(rows, n, "05_ranking_by_style.png")
    order_effect(rows, n, "06_order_check.png")
    h1_encouraging(rows, n, "07_H1_encouraging_vs_not.png")
    h2_tailored_minus_generic(rows, n, "08_H2_tailored_minus_generic.png")
    h3_mechanism(rows, n, "09_H3_appraisal_vs_motivation.png")
    backfire(rows, n, "10_backfire_judged_vs_hollow.png")


if __name__ == "__main__":
    main()
