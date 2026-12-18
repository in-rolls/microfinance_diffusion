"""Placebo: random households in place of the leaders.

For each draw, pick as many random households in each village as it has
leaders and average their diffusion centrality at the village's own T. Random
seed sets keep each village's network and calendar but not the leaders'
positions, so the share of draws that 'predict' take-up shows how much
significance the village and its exposure supply on their own. It cannot
apportion that between network and calendar.

Run without controls and with the paper's five; HC1 errors, two-sided p-values
from t(n - k), as Stata reports them.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from centralities import diffusion_centrality
from common import (
    CONTROLS,
    DERIVED,
    MONTHS,
    TABS,
    VILLAGES,
    load_cross_section,
    load_village,
    trimesters,
)

DRAWS = 2000
SEED = 20130726


def fit(y, x, controls):
    columns = x[:, None] if controls is None else np.column_stack([x, controls])
    result = sm.OLS(y, sm.add_constant(columns)).fit(cov_type="HC1", use_t=True)
    return result.tvalues[1], result.pvalues[1]


def main():
    rng = np.random.default_rng(SEED)
    cross = load_cross_section().set_index("village").loc[VILLAGES]
    y = cross["mf"].to_numpy()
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

    lines = [
        "# Placebo: random seed sets in place of the leaders",
        "",
        f"{DRAWS} draws; diffusion centrality at each village's own T; HC1, "
        "two-sided t(n - k) p-values.",
        "",
        "| Controls | Draws with p < 0.05, t > 0 | Median placebo t | Leaders' t | "
        "Leaders' percentile | Draws with t ≥ leaders' |",
        "|---|---|---|---|---|---|",
    ]
    saved = {}
    for label, controls in [("None", None), ("Paper's five", cross[CONTROLS])]:
        controls = None if controls is None else controls.to_numpy()
        results = np.array([fit(y, row, controls) for row in draws])
        t, p = results[:, 0], results[:, 1]
        leaders_t, _ = fit(y, np.array(leader_means), controls)
        saved[label] = t
        lines.append(
            f"| {label} | {np.mean((p < 0.05) & (t > 0)):.1%} | "
            f"{np.median(t):.2f} | {leaders_t:.2f} | "
            f"{100 * np.mean(t < leaders_t):.1f} | {np.mean(t >= leaders_t):.1%} |"
        )
    pd.DataFrame(saved).to_csv(DERIVED / "placebo_t.csv", index=False)
    (TABS / "placebo.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
