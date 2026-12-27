# Matplotlib charts. Each function builds a figure and returns it (used by app.py and eda.py).
import matplotlib.pyplot as plt
import numpy as np

import analysis

# one colour per series (these work on a white and on a dark background)
COLORS = {"XAUUSD": "#E3A008", "AUDUSD": "#0E9AA7", "USDJPY": "#7C5CFA", "DXY": "#E5484D"}


def set_theme(name):
    """app.py calls this with "Light" or "Dark". It sets the background, text and line colours."""
    if name == "Dark":
        background, text, grid = "#0E1117", "#E6E8EB", "#262730"
    else:
        background, text, grid = "#FFFFFF", "#1F2933", "#E5E7EB"

    plt.rcParams["figure.facecolor"] = background
    plt.rcParams["axes.facecolor"] = background
    plt.rcParams["savefig.facecolor"] = background
    plt.rcParams["text.color"] = text
    plt.rcParams["axes.labelcolor"] = text
    plt.rcParams["xtick.color"] = text
    plt.rcParams["ytick.color"] = text
    plt.rcParams["axes.edgecolor"] = grid
    plt.rcParams["grid.color"] = grid
    plt.rcParams["axes.grid"] = True
    plt.rcParams["axes.axisbelow"] = True
    plt.rcParams["axes.spines.top"] = False
    plt.rcParams["axes.spines.right"] = False
    plt.rcParams["legend.frameon"] = False
    # boxplot lines (used in returns_boxplot)
    for part in ["boxprops", "whiskerprops", "capprops"]:
        plt.rcParams["boxplot." + part + ".color"] = text
    plt.rcParams["boxplot.flierprops.markeredgecolor"] = text
    plt.rcParams["boxplot.medianprops.color"] = COLORS["XAUUSD"]


def rebased_chart(view):
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    rebased = analysis.rebase(view)
    for name in analysis.SERIES:
        ax.plot(rebased.index, rebased[name], label=name, color=COLORS[name])
    ax.set_title("Rebased to 100 at start")
    ax.set_ylabel("index (start = 100)")
    ax.legend()
    return fig


def period_change_chart(periods):
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    order = list(analysis.PERIODS)
    x = np.arange(len(order))
    width = 0.2
    for i, name in enumerate(analysis.SERIES):
        part = periods[periods["series"] == name].set_index("period").loc[order]
        ax.bar(x + i * width, part["change_pct"], width, label=name, color=COLORS[name])
    ax.set_xticks(x + 1.5 * width, order)
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.set_ylabel("% change")
    ax.set_title("Change over each period (%)")
    ax.legend()
    return fig


def correlation_heatmap(corr):
    fig, ax = plt.subplots(figsize=(5, 4), layout="constrained")
    image = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    names = list(corr.columns)
    ax.set_xticks(range(len(names)), names)
    ax.set_yticks(range(len(names)), names)
    ax.grid(False)
    for i in range(len(names)):
        for j in range(len(names)):
            value = corr.values[i, j]
            text_color = "black" if abs(value) < 0.5 else "white"   # readable on pale and dark squares
            ax.text(j, i, f"{value:.2f}", ha="center", va="center", color=text_color)
    fig.colorbar(image, ax=ax)
    return fig


def rolling_chart(rolling, other, window):
    fig, ax = plt.subplots(figsize=(10, 3.5), layout="constrained")
    ax.plot(rolling.index, rolling.values, color=COLORS[other])
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.set_ylim(-1, 1)
    ax.set_title(f"{window}-day rolling correlation: gold vs {other}")
    return fig


def lag_chart(lags):
    fig, ax = plt.subplots(figsize=(10, 3), layout="constrained")
    ax.bar([f"lag {k}" for k in lags.index], lags.values, color=COLORS["AUDUSD"])
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.set_ylabel("correlation")
    return fig


def returns_scatter(view, other):
    fig, ax = plt.subplots(figsize=(5, 4), layout="constrained")
    ax.scatter(view[other + "_ret"], view["XAUUSD_ret"], s=8, alpha=0.6, color=COLORS[other])
    ax.set_xlabel(other + " daily return")
    ax.set_ylabel("XAUUSD daily return")
    ax.set_title(f"Gold vs {other}")
    return fig


def returns_boxplot(view):
    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    groups = [view[name + "_ret"] for name in analysis.SERIES]
    ax.boxplot(groups)
    ax.set_xticks([1, 2, 3, 4], analysis.SERIES)
    ax.set_ylabel("daily log return")
    ax.set_title("Spread of daily returns")
    return fig