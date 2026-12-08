"""Charts for the 'Changing How Setbacks Feel' survey results.

    python3 analysis/make_charts.py path/to/long.csv

Reads the admin page's Long-format export (one row per participant x message style) and writes PNGs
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


if __name__ == "__main__":
    main()
