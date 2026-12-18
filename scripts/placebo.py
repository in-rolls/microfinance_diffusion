"""Placebo: random households in place of the leaders.

For each draw, pick as many random households in each village as it has
leaders, average their diffusion centrality at the village's own T, and regress
take-up on that average with no controls (HC1). If the leaders' t-statistic is
ordinary among random seed sets, the significance belongs to the village and
its exposure, not to who the leaders are.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from centralities import diffusion_centrality
from common import MONTHS, TABS, VILLAGES, load_cross_section, load_village, trimesters

DRAWS = 2000
SEED = 20130726


def t_stat(y, x):
    fit = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HC1")
    return fit.tvalues[1]


def main():
    rng = np.random.default_rng(SEED)
    y = load_cross_section().set_index("village").loc[VILLAGES, "mf"].to_numpy()
    scores, leader_means, counts = [], [], []
    for k in range(len(VILLAGES)):
        adjacency, leader, _, _ = load_village(k)
        t_own = trimesters(MONTHS[k])
        eigenvalue = np.linalg.eigvalsh(adjacency)[-1]
        dc = diffusion_centrality(adjacency, 1 / eigenvalue, {t_own})[t_own]
        scores.append(dc)
        leader_means.append(dc[leader].mean())
        counts.append(int(leader.sum()))

    draws = np.array(
        [
            [
                rng.choice(s, size=c, replace=False).mean()
                for s, c in zip(scores, counts)
            ]
            for _ in range(DRAWS)
        ]
    )
    placebo_t = np.array([t_stat(y, row) for row in draws])
    leaders_t = t_stat(y, np.array(leader_means))
    share_significant = np.mean(placebo_t > 1.96)
    percentile = np.mean(placebo_t < leaders_t)
    lines = [
        "# Placebo: random seed sets in place of the leaders",
        "",
        f"{DRAWS} draws; diffusion centrality at each village's own T; "
        "no controls; HC1.",
        "",
        "| Quantity | Note | Recomputed |",
        "|---|---|---|",
        "| Share of draws significant at 5% (t > 1.96) | 43% | "
        f"{share_significant:.0%} |",
        f"| Median placebo t | 1.86 | {np.median(placebo_t):.2f} |",
        f"| Leaders' t | 3.02 | {leaders_t:.2f} |",
        f"| Leaders' percentile among draws | 94th | {100 * percentile:.0f}th |",
    ]
    pd.Series(placebo_t).to_csv(
        TABS.parent / "data" / "derived" / "placebo_t.csv", index=False, header=["t"]
    )
    (TABS / "placebo.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
