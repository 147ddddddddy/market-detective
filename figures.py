"""Run directly to redraw the README graphics from the recorded tables."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

INK = "#152b45"
TEAL = "#047965"
GOLD = "#B64A17"
BLUE = "#3063A2"
MUTED = "#5A6C7E"
COLORS = [INK, GOLD, TEAL, "#728298"]
USD = FuncFormatter(lambda v, _: f"${v/1000:g}k")
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.spines.bottom": False})


def header(fig, label, title, note):
    fig.text(.045, .915, label, fontsize=10, color=TEAL, weight="bold")
    fig.text(.045, .825, title, fontsize=19, weight="bold")
    fig.text(.045, .755, note, fontsize=11, color=MUTED)


def save(fig, path):
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def holdout_figure(table, path):
    fig = plt.figure(figsize=(11, 4.7))
    header(fig, "MARKET DETECTIVE     /     SPY     /     2016–2025",
           "Buy and hold led on returns and had the deepest drawdown",
           "Starting balance of $10,000   ·   2 bp per side   ·   Random uses one draw with seed 42")
    table = table.sort_values("final_usd", ascending=False)
    colors = [COLORS[i] for i in table.index]
    for k, (var, title, left, limit) in enumerate([
        ("cagr_pct", "Annualized return", .218, (-2.7, 19)),
        ("max_drawdown_pct", "Maximum drawdown", .625, (-42, 0))]):
        ax = fig.add_axes([left, .09, .325, .52])
        ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=12)
        ax.set_xlim(*limit)
        ax.barh(range(4), table[var], color=colors, height=.49)
        ax.axvline(0, color="#a6b4c1", lw=1)
        ax.set_yticks(range(4), labels=table.strategy if k == 0 else [""]*4)
        ax.tick_params(axis="y", length=0, pad=16, labelcolor=INK)
        ax.set_xticks([])
        ax.invert_yaxis()
        for i, v in enumerate(table[var]):
            offset = min(0, v) - .8 if k else max(0, v) + .38
            ax.text(offset, i, f"{v:.2f}%", ha="right" if k else "left", va="center",
                    fontsize=10, weight="bold")
    save(fig, path)


def cost_figure(costs, path):
    fig = plt.figure(figsize=(11, 5.2))
    header(fig, "MARKET DETECTIVE     /     SPY     /     2000–2015",
           "Trading costs reversed the ranking near 2.35 bp per side",
           "Mean reversion traded 702 times, counting each buy and sale separately. MA50 traded 291 times.")
    ax = fig.add_axes([.11, .17, .795, .50])
    for key, color, label, shape in [
        ("mean_reversion_usd", GOLD, "Mean reversion", "o"),
        ("ma50_usd", TEAL, "MA50 trend", "s")]:
        ax.plot(costs.one_way_bps, costs[key], marker=shape, color=color, lw=2.4, label=label)
        ax.text(10.18, costs[key].iloc[-1], f"${costs[key].iloc[-1]:,.0f}", va="center",
                fontsize=10, color=color, weight="bold")
    ax.grid(axis="y", color="#e1e7ee")
    ax.axhline(10000, color=MUTED, ls="--", lw=.9, label="Starting capital")
    ax.set_xlim(-.2, 10.38)
    ax.set_xticks(costs.one_way_bps)
    ax.set_xlabel("One-way cost (basis points)", labelpad=10)
    ax.yaxis.set_major_formatter(USD)
    ax.set_ylabel("Ending balance", labelpad=10)
    ax.legend(frameon=False, loc="upper right", fontsize=10)
    save(fig, path)


def paths_figure(curves, title, note, path):
    fig = plt.figure(figsize=(11, 5.6))
    header(fig, "MARKET DETECTIVE     /     SPY", title, note)
    ax = fig.add_axes([.095, .115, .855, .49])
    for name, color in zip(curves.columns, COLORS):
        ax.plot(curves.index, curves[name], lw=1.45, color=color, label=name)
    ax.axhline(10000, color=MUTED, ls="--", lw=.9)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.015), ncol=4, frameon=False, fontsize=10)
    ax.grid(axis="y", color="#e1e7ee")
    ax.yaxis.set_major_formatter(USD)
    ax.margins(x=0)
    save(fig, path)


def histogram(balances, mr, bh, path):
    fig = plt.figure(figsize=(11, 5.6))
    header(fig, "MARKET DETECTIVE     /     SPY     /     2000–2015",
           "How often did random dates beat the three-day rule?",
           f"{int((balances > mr).sum()):,} of {len(balances):,} random portfolios finished ahead of mean reversion, before costs.")
    ax = fig.add_axes([.095, .145, .84, .48])
    ax.hist(balances, bins=40, color=BLUE, edgecolor="white")
    for x, label, color in [(10000, "Initial capital", MUTED), (mr, "Mean reversion", GOLD),
                            (bh, "Buy and hold", INK)]:
        ax.axvline(x, color=color, ls="--", lw=2, label=label)
    ax.set_ylabel("Simulations")
    ax.set_xlabel("Ending balance")
    ax.xaxis.set_major_formatter(USD)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.015), ncol=3, frameon=False)
    save(fig, path)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent / "recorded"
    holdout_figure(pd.read_csv(base / "holdout.csv"), base / "holdout.png")
    cost_figure(pd.read_csv(base / "costs.csv"), base / "costs.png")
