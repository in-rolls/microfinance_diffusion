"""Figure 1.

(A) The authors' communication centrality tracks months of exposure.
(B) Take-up after the same number of trimesters in every village, against
centrality over the matching horizon: take-up points per standard deviation of
each measure, with 95% confidence intervals (HC1, t tails), paper's controls.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from common import CONTROLS, DERIVED, FIGS, STATA, load_cross_section  # noqa: E402

INK = "#333333"
GRID = "#e6e6e6"
SERIES = [
    ("Communication", "cc_t{h}", "#2a6fb0", "o"),
    ("Diffusion", "dc_t{h}", "#c0504d", "s"),
    ("Eigenvector, relative to village", "eigenvector_relative", "#4a8c3f", "D"),
]
PERIODS = range(1, 6)


def style(ax):
    ax.grid(color=GRID, linewidth=0.6, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK)


def load_panel():
    data = load_cross_section()
    data = data.merge(pd.read_csv(DERIVED / "centralities.csv"), on="village")
    data = data.merge(pd.read_csv(DERIVED / "communication.csv"), on="village")
    panel = pd.read_stata(STATA / "panel.dta")
    panel["village"] = panel["village"].astype(int)
    takeup = panel.pivot(index="village", columns="t", values="dynamicMF_empirical")
    takeup.columns = [f"mf_p{int(t)}" for t in takeup.columns]
    return data.merge(takeup, left_on="village", right_index=True)


def per_sd_effect(data, period, column):
    subset = data.dropna(subset=[f"mf_p{period}"])
    x = sm.add_constant(subset[[column] + CONTROLS])
    fit = sm.OLS(subset[f"mf_p{period}"], x).fit(cov_type="HC1", use_t=True)
    scale = 100 * subset[column].std()
    low, high = fit.conf_int().loc[column]
    return fit.params[column] * scale, low * scale, high * scale


def main():
    data = load_panel()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), constrained_layout=True)

    ax = axes[0]
    x, y = data["months"], data["communication_centrality_leader"]
    ax.scatter(x, y, s=28, color="#2a6fb0", edgecolor="white", linewidth=0.8, zorder=3)
    slope, intercept = np.polyfit(x, y, 1)
    grid = np.linspace(x.min(), x.max(), 50)
    ax.plot(grid, intercept + slope * grid, color=INK, linewidth=1.2, alpha=0.6)
    ax.text(
        0.03,
        0.95,
        f"r = {np.corrcoef(x, y)[0, 1]:.2f}",
        transform=ax.transAxes,
        va="top",
        color=INK,
    )
    ax.set_xlabel("Months since BSS entered the village", color=INK)
    ax.set_ylabel("Leaders' communication centrality\n(authors' series)", color=INK)
    ax.set_title(
        "A. The published measure tracks exposure", loc="left", fontsize=11, color=INK
    )
    style(ax)

    ax = axes[1]
    for i, (label, pattern, color, marker) in enumerate(SERIES):
        offset = (i - 1) * 0.15
        points = [per_sd_effect(data, t, pattern.format(h=t + 1)) for t in PERIODS]
        est, low, high = map(np.array, zip(*points))
        ax.errorbar(
            np.array(PERIODS) + offset,
            est,
            yerr=[est - low, high - est],
            fmt=marker,
            color=color,
            markersize=6,
            capsize=0,
            elinewidth=1.4,
            label=label,
            zorder=3,
        )
    ax.axhline(0, color=INK, linewidth=0.8)
    counts = [int(data[f"mf_p{t}"].notna().sum()) for t in PERIODS]
    ax.set_xticks(list(PERIODS), [f"{t}\n(N = {n})" for t, n in zip(PERIODS, counts)])
    ax.set_xlabel("Trimesters since BSS entered (villages observed)", color=INK)
    ax.set_ylabel("Take-up points per SD of centrality", color=INK)
    ax.set_title(
        "B. Same elapsed time in every village", loc="left", fontsize=11, color=INK
    )
    style(ax)

    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="outside lower right", ncol=3, frameon=False, fontsize=9
    )
    FIGS.mkdir(exist_ok=True)
    fig.savefig(FIGS / "figure1.png", dpi=200)


if __name__ == "__main__":
    main()
