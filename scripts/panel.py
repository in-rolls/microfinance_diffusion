"""Matched-horizon test on the authors' panel.

The cross-sectional outcome is take-up at each village's last observation, so
villages differ in how long the lender had been there. panel.dta records
empirical take-up after each trimester t. Taking every village observed at the
same t and computing centrality over the same horizon compares take-up and
centrality at the same elapsed time, with no exposure difference left to
absorb.

Horizon alignment follows the authors: a village's last observed trimester is
ceil(months / 4) and its model T is that plus one, so take-up at trimester t is
matched to centrality at T = t + 1. Matching to T = t instead is shown as a
check. Villages observed at larger t are those with longer exposure, so N falls
as t rises. Controls are the paper's five; HC1 errors with t(n - k) p-values,
and HC3 p-values alongside.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from common import CONTROLS, DERIVED, STATA, TABS, load_cross_section

PERIODS = range(1, 6)


def fit(data, outcome, measure, cov="HC1"):
    x = sm.add_constant(data[[measure] + CONTROLS])
    return sm.OLS(data[outcome], x).fit(cov_type=cov, use_t=True)


def measures(horizon):
    return {
        "Communication": f"cc_t{horizon}",
        "Diffusion": f"dc_t{horizon}",
        "Diffusion relative": f"dc_rel_t{horizon}",
        "Eigenvector": "eigenvector_centrality_leader",
        "Eigenvector relative": "eigenvector_relative",
    }


def main():
    cross = load_cross_section()
    cross = cross.merge(pd.read_csv(DERIVED / "centralities.csv"), on="village")
    cross = cross.merge(pd.read_csv(DERIVED / "communication.csv"), on="village")
    panel = pd.read_stata(STATA / "panel.dta")
    panel["village"] = panel["village"].astype(int)
    takeup = panel.pivot(index="village", columns="t", values="dynamicMF_empirical")
    takeup.columns = [f"mf_p{int(t)}" for t in takeup.columns]
    data = cross.merge(takeup, left_on="village", right_index=True, validate="1:1")

    lines = [
        "# Matched-horizon test on panel.dta",
        "",
        "Outcome: empirical take-up after trimester t (panel.dta). Centrality "
        "over horizon T = t + 1. Paper's five controls. Cells: coefficient "
        "(HC1 SE), p (HC1, t tails) / p (HC3).",
        "",
    ]
    for offset, title in [(1, "T = t + 1 (authors' alignment)"), (0, "T = t (check)")]:
        lines += [f"## {title}", ""]
        header = "| Measure | " + " | ".join(
            f"t = {t} (N = {data[f'mf_p{t}'].notna().sum()})" for t in PERIODS
        )
        lines += [header + " |", "|---" * (len(PERIODS) + 1) + "|"]
        for label in measures(2):
            cells = []
            for t in PERIODS:
                column = measures(t + offset)[label]
                subset = data.dropna(subset=[f"mf_p{t}"])
                if column not in subset:
                    cells.append("")
                    continue
                hc1 = fit(subset, f"mf_p{t}", column)
                hc3 = fit(subset, f"mf_p{t}", column, cov="HC3")
                cells.append(
                    f"{hc1.params[column]:.3f} ({hc1.bse[column]:.3f}), "
                    f"{hc1.pvalues[column]:.2f} / {hc3.pvalues[column]:.2f}"
                )
            lines.append(f"| {label} | " + " | ".join(cells) + " |")
        lines.append("")

    first = data["mf_p1"]
    early = sm.OLS(first, sm.add_constant(data[["trimesters"] + CONTROLS])).fit(
        cov_type="HC1", use_t=True
    )
    gap = (
        data["mf"]
        - data[[f"mf_p{int(t)}" for t in range(1, 10)]].ffill(axis=1).iloc[:, -1]
    ).abs()
    lines += [
        "## Is exposure early selection or later accumulation?",
        "",
        f"- Take-up after trimester 1: mean {first.mean():.3f}, against "
        f"{data['mf'].mean():.3f} eventually.",
        f"- corr(take-up after trimester 1, eventual T): "
        f"{np.corrcoef(first, data['trimesters'])[0, 1]:.3f}; with controls, "
        f"T coefficient {early.params['trimesters']:.4f} "
        f"(p = {early.pvalues['trimesters']:.2f}).",
        f"- Largest gap between panel take-up at the last trimester and the "
        f"cross-sectional mf: {gap.max():.3f}.",
    ]
    (TABS / "panel.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
