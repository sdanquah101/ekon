"""Figures for the open-data results. Reads outputs/tables, writes outputs/figures/*.png.

Usage: python -I scripts/10_figures.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "outputs", "tables")
FIG = os.path.join(ROOT, "outputs", "figures")
os.makedirs(FIG, exist_ok=True)

COUNTRIES = ["GH", "NG", "KE", "RW", "ZA", "PT", "CL"]
NAMES = {"GH": "Ghana", "NG": "Nigeria", "KE": "Kenya", "RW": "Rwanda", "ZA": "South Africa",
         "PT": "Portugal", "CL": "Chile"}
# reference categorical palette, fixed order (light mode)
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
COLOR = dict(zip(COUNTRIES, SLOT))
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
STEPS = ["1 all authors", "2 first authors", "3 last (senior) authors", "4 corresponding authors"]
STEP_LABEL = ["All\nauthors", "First\nauthors", "Last\n(senior)", "Corres-\nponding"]
GROUPS = ["Computer science", "Engineering", "Physical sciences", "Life sciences"]
NOTE = ("Gender inferred from first names (WGND 2.0, threshold 0.90): binary, records how a name is usually "
        "gendered, not identity; initials-only names excluded. Provisional until hand validation.")

plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.titlecolor": TEXT,
                     "axes.spines.top": False, "axes.spines.right": False})


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def pct(ax):
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))


def gradient_by_field():
    g = pd.read_csv(os.path.join(TAB, "q1_gradient_country_field.csv"))
    fig, axes = plt.subplots(1, 4, figsize=(13, 4.6), sharey=True)
    for ax, fg in zip(axes, GROUPS):
        s = g[g.field_group == fg]
        for cc in COUNTRIES:
            c = s[s.country == cc].set_index("step").reindex(STEPS)
            ok = ~c.small_cell.fillna(True).astype(bool)
            y = c.share_women.where(ok)
            ls = "-" if cc in {"GH", "NG", "KE", "RW", "ZA"} else (0, (4, 2))
            ax.plot(range(4), y.values, color=COLOR[cc], lw=2, ls=ls, marker="o", ms=5,
                    mec="white", mew=1.2, label=NAMES[cc])
        ax.set_title(fg, fontsize=10, loc="left")
        ax.set_xticks(range(4), STEP_LABEL, fontsize=8)
        style(ax)
    pct(axes[0])
    axes[0].set_ylabel("Women's share (known gender)")
    axes[-1].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0),
                    title="Solid: Africa\nDashed: comparators", title_fontsize=8)
    fig.suptitle("Q1. Women's share at each step of the builder gradient, 2010-2025",
                 x=0.01, ha="left", fontsize=12, color=TEXT)
    fig.text(0.01, 0.005, NOTE + " Position steps exclude country x field cells with alphabetical author order; "
             "cells under 30 people not drawn.", fontsize=7, color=TEXT2, wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(os.path.join(FIG, "fig1_builder_gradient_by_field.png"), dpi=200)
    plt.close(fig)


def builder_ratio():
    g = pd.read_csv(os.path.join(TAB, "q1_gradient_country_field.csv"))
    loc = pd.read_csv(os.path.join(TAB, "q1_gradient_country_field_local.csv"))
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.8), sharex=True, sharey=True)
    for ax, fg in zip(axes, GROUPS):
        for i, cc in enumerate(COUNTRIES):
            for step, col, off in [("2 first authors", SLOT[0], -0.15), ("3 last (senior) authors", SLOT[1], 0.15)]:
                r = g[(g.field_group == fg) & (g.country == cc) & (g.step == step)]
                rl = loc[(loc.field_group == fg) & (loc.country == cc) & (loc.step == step)]
                if r.empty or bool(r.small_cell.iloc[0]):
                    continue
                ax.plot(r.builder_ratio, i + off, "o", color=col, ms=6, mec="white", mew=1)
                if not rl.empty and not bool(rl.small_cell.iloc[0]):
                    ax.plot(rl.builder_ratio, i + off, "|", color=col, ms=9, mew=1.6)
        ax.axvline(1, color=TEXT2, lw=1)
        ax.set_title(fg, fontsize=10, loc="left")
        ax.set_yticks(range(len(COUNTRIES)), [NAMES[c] for c in COUNTRIES])
        ax.grid(axis="x", color=GRID)
        ax.tick_params(length=0)
        ax.set_xlabel("Builder ratio")
    axes[0].invert_yaxis()  # shared y: invert once
    h = [plt.Line2D([], [], color=SLOT[0], marker="o", ls="", label="First author, all authors"),
         plt.Line2D([], [], color=SLOT[1], marker="o", ls="", label="Last author, all authors"),
         plt.Line2D([], [], color=TEXT2, marker="|", ls="", ms=9, mew=1.6, label="Same, local authors only")]
    axes[-1].legend(handles=h, frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle("Q1. Builder ratio: women's share of lead roles / women's share of all authors (1 = parity with presence)",
                 x=0.01, ha="left", fontsize=11, color=TEXT)
    fig.text(0.01, 0.005, NOTE, fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(os.path.join(FIG, "fig2_builder_ratio.png"), dpi=200)
    plt.close(fig)


def deciles():
    q = pd.read_csv(os.path.join(TAB, "q2_deciles.csv"))
    fig, axes = plt.subplots(1, 7, figsize=(15, 3.6), sharey=True)
    for ax, cc in zip(axes, COUNTRIES):
        s = q[q.country == cc]
        for step, col in [("all authors", "#9c9c9c"), ("first authors", SLOT[0]), ("last authors", SLOT[1])]:
            t = s[s.step == step].sort_values("decile")
            t = t[~t.small_cell.astype(bool)]
            ax.plot(t.decile, t.share_women, color=col, lw=2, marker="o", ms=3.5, label=step.capitalize())
        ax.set_title(NAMES[cc], fontsize=10, loc="left")
        ax.set_xticks([1, 5, 10])
        ax.set_xlabel("Citation decile")
        style(ax)
    pct(axes[0])
    axes[0].set_ylabel("Women's share")
    axes[-1].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle("Q2. Women's share by decile of within-field, within-year citation percentile (10 = top decile)",
                 x=0.01, ha="left", fontsize=11, color=TEXT)
    fig.text(0.01, 0.005, NOTE + " Citation rank is a proxy for frontier work, not a novelty score.",
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    fig.savefig(os.path.join(FIG, "fig3_frontier_deciles.png"), dpi=200)
    plt.close(fig)


def q4_scatter():
    c = pd.read_csv(os.path.join(TAB, "q4_country_level.csv"))
    cells = pd.read_csv(os.path.join(TAB, "q4_country_field_cells.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, y, lab in [(axes[0], "share_first_local", "first"), (axes[1], "share_last_local", "last")]:
        s = c.dropna(subset=["FRESP.THC", y])
        for _, r in s.iterrows():
            ax.plot(r["FRESP.THC"], r[y], "o", color=COLOR[r.country], ms=8, mec="white", mew=1.2)
            ax.annotate(NAMES[r.country], (r["FRESP.THC"], r[y]), xytext=(5, 3),
                        textcoords="offset points", fontsize=8, color=TEXT)
        lim = (0.1, 0.55)
        ax.plot(lim, lim, color=GRID, lw=1)
        ax.set_xlim(lim)
        ax.set_xlabel("Women's share of researchers (UNESCO, latest)")
        ax.set_ylabel(f"Women's share of local {lab} authors, 2015-25")
        pct(ax)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        style(ax)
        ax.set_title(f"Country level: {lab} authors", fontsize=10, loc="left")
    ax = axes[2]
    for cc in COUNTRIES:
        s = cells[cells.country == cc]
        ax.plot(s.share_all, s.share_last, "o", color=COLOR[cc], ms=5, alpha=0.85, mec="white", mew=0.6,
                label=NAMES[cc])
    ax.plot((0, 0.7), (0, 0.7), color=GRID, lw=1)
    ax.set_xlabel("Women's share of all local authors")
    ax.set_ylabel("Women's share of local last authors")
    pct(ax)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    style(ax)
    ax.set_title("Country x field cells, 2015-25", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    fig.suptitle("Q4. Does participation predict builder share? (grey line = equal shares)",
                 x=0.01, ha="left", fontsize=11, color=TEXT)
    fig.text(0.01, 0.005, NOTE, fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(os.path.join(FIG, "fig4_participation_vs_builders.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    gradient_by_field()
    builder_ratio()
    deciles()
    q4_scatter()
    print("figures written")
