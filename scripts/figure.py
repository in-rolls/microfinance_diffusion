"""Figure 1: (A) the authors' communication centrality tracks months of exposure;
(B) at one common horizon, simulated communication centrality does not predict
take-up once the paper's controls are partialled out of both axes (an
added-variable plot, so the fitted slope is the regression coefficient)."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from common import COMMON_T, CONTROLS, FIGS  # noqa: E402
from regressions import load  # noqa: E402

INK = "#333333"
MARK = "#2a6fb0"


def panel(ax, x, y, xlabel, ylabel, title):
    ax.scatter(x, y, s=28, color=MARK, edgecolor="white", linewidth=0.8, zorder=3)
    slope, intercept = np.polyfit(x, y, 1)
    grid = np.linspace(x.min(), x.max(), 50)
    ax.plot(grid, intercept + slope * grid, color=INK, linewidth=1.2, alpha=0.6)
    ax.set_xlabel(xlabel, color=INK)
    ax.set_ylabel(ylabel, color=INK)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.text(
        0.03,
        0.95,
        f"r = {np.corrcoef(x, y)[0, 1]:.2f}",
        transform=ax.transAxes,
        va="top",
        color=INK,
    )
    ax.grid(color="#e6e6e6", linewidth=0.6, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK)


def residual(d, column):
    return sm.OLS(d[column], sm.add_constant(d[CONTROLS])).fit().resid


def main():
    d = load()
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), constrained_layout=True)
    panel(
        axes[0],
        d.months,
        d.communication_centrality_leader,
        "Months since BSS entered the village",
        "Leaders' communication centrality\n(authors' series)",
        "A. The published measure tracks exposure",
    )
    panel(
        axes[1],
        residual(d, f"cc_t{COMMON_T}"),
        residual(d, "mf"),
        f"Leaders' communication centrality (residual),\n"
        f"simulated, {COMMON_T}-trimester horizon in every village",
        "Non-leader take-up (residual)",
        "B. Same horizon, net of the paper's controls",
    )
    FIGS.mkdir(exist_ok=True)
    fig.savefig(FIGS / "figure1.png", dpi=200)


if __name__ == "__main__":
    main()
