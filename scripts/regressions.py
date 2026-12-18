"""Village-level regressions behind the note.

Every regression is OLS of non-leader take-up (mf) on a centrality measure and
the paper's five controls, N = 43, as in the authors' makeScienceTable3.do.
Standard errors are HC1 (Stata's `robust`) with Student-t tails on the residual
degrees of freedom, as Stata reports them. Because N is small and a few
villages have high leverage, each specification is also shown with HC3 errors,
leave-one-village-out p-values, adjusted R² and leave-one-out prediction error.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from common import COMMON_T, CONTROLS, DERIVED, HORIZONS, TABS, load_cross_section


def load():
    data = load_cross_section()
    data = data.merge(pd.read_csv(DERIVED / "centralities.csv"), on="village")
    data = data.merge(pd.read_csv(DERIVED / "communication.csv"), on="village")
    assert len(data) == 43
    return data


def ols(data, regressors, controls=CONTROLS, cov="HC1"):
    x = sm.add_constant(data[list(regressors) + list(controls)])
    return sm.OLS(data["mf"], x).fit(cov_type=cov, use_t=True)


def cell(fit, name):
    return f"{fit.params[name]:.3f} ({fit.bse[name]:.3f})"


def loo_rmse(data, regressors):
    """Root mean squared error, in points, predicting each village from the rest."""
    x = sm.add_constant(data[list(regressors) + CONTROLS]).to_numpy()
    fit = sm.OLS(data["mf"].to_numpy(), x).fit()
    leverage = fit.get_influence().hat_matrix_diag
    return 100 * np.sqrt(np.mean((fit.resid / (1 - leverage)) ** 2))


C = f"common T = {COMMON_T}"
SPECS = [
    ("Controls only", None, False),
    ("Communication centrality", "communication_centrality_leader", False),
    ("Diffusion centrality", "diffusion_centrality_leader", False),
    ("Eigenvector centrality", "eigenvector_centrality_leader", False),
    ("Betweenness centrality", "between_centrality_leader", False),
    ("Degree", "degree_leader", False),
    ("Exposure only", None, True),
    ("Communication + exposure", "communication_centrality_leader", True),
    ("Diffusion + exposure", "diffusion_centrality_leader", True),
    ("Eigenvector + exposure", "eigenvector_centrality_leader", True),
    ("Betweenness + exposure", "between_centrality_leader", True),
    (f"Communication, {C}", f"cc_t{COMMON_T}", False),
    (f"Diffusion, {C}", f"dc_t{COMMON_T}", False),
    (f"Communication, {C}, + exposure", f"cc_t{COMMON_T}", True),
    (f"Diffusion, {C}, + exposure", f"dc_t{COMMON_T}", True),
    ("Diffusion relative to village mean + exposure", "dc_own_relative", True),
    (f"Diffusion relative, {C}, + exposure", f"dc_rel_t{COMMON_T}", True),
    ("Eigenvector relative to village mean + exposure", "eigenvector_relative", True),
]


def regressors_of(measure, exposure):
    return [m for m in [measure, "trimesters" if exposure else None] if m]


def main_table(d):
    lines = [
        "| Specification | Centrality coef. (SE) | p | Exposure coef. (SE) | R² "
        "| Adj. R² | LOO RMSE (pts) |",
        "|---|---|---|---|---|---|---|",
    ]
    for label, measure, exposure in SPECS:
        regressors = regressors_of(measure, exposure)
        fit = ols(d, regressors)
        coef = cell(fit, measure) if measure else ""
        p = f"{fit.pvalues[measure]:.3f}" if measure else ""
        exp = cell(fit, "trimesters") if exposure else ""
        lines.append(
            f"| {label} | {coef} | {p} | {exp} | {fit.rsquared:.3f} | "
            f"{fit.rsquared_adj:.3f} | {loo_rmse(d, regressors):.2f} |"
        )
    return lines


def sensitivity_table(d):
    """p-values under HC1, HC3, and dropping each village in turn."""
    lines = [
        "| Specification | Coef. | p (HC1) | p (HC3) | Largest p dropping one "
        "village (village) | Coef. range dropping one village |",
        "|---|---|---|---|---|---|",
    ]
    for label, measure, exposure in SPECS:
        if measure is None and not exposure:
            continue
        name = measure or "trimesters"
        regressors = regressors_of(measure, exposure)
        full = ols(d, regressors)
        hc3 = ols(d, regressors, cov="HC3")
        drops = []
        for village in d["village"]:
            fit = ols(d[d["village"] != village], regressors)
            drops.append((fit.pvalues[name], fit.params[name], village))
        worst = max(drops)
        coefs = [c for _, c, _ in drops]
        lines.append(
            f"| {label} | {full.params[name]:.3f} | {full.pvalues[name]:.3f} | "
            f"{hc3.pvalues[name]:.3f} | {worst[0]:.3f} ({worst[2]}) | "
            f"{min(coefs):.3f} to {max(coefs):.3f} |"
        )
    return lines


def r2_of(y, x):
    return sm.OLS(y, sm.add_constant(x)).fit().rsquared


def text_numbers(d):
    out = []
    log_t = np.log(d.trimesters)
    cc, dc = d.communication_centrality_leader, d.diffusion_centrality_leader
    out.append(
        (
            "R² of log communication centrality on log T",
            f"{r2_of(np.log(cc), log_t):.3f}",
        )
    )
    out.append(
        ("R² of log diffusion centrality on log T", f"{r2_of(np.log(dc), log_t):.3f}")
    )
    out.append(("corr(communication centrality, months)", f"{cc.corr(d.months):.3f}"))
    out.append(("corr(diffusion centrality, T)", f"{dc.corr(d.trimesters):.3f}"))
    out.append(("Mean take-up", f"{d.mf.mean():.1%}"))
    exposure = ols(d, ["trimesters"])
    out.append(
        (
            "Take-up points per trimester of exposure (SE)",
            f"{100 * exposure.params['trimesters']:.1f} "
            f"({100 * exposure.bse['trimesters']:.1f})",
        )
    )
    months = ols(d, ["months"])
    out.append(
        (
            "Exposure in months instead: coef (SE), R²",
            f"{cell(months, 'months')}, {months.rsquared:.3f}",
        )
    )

    pvalues = [ols(d, [f"dc_t{t}"]).pvalues[f"dc_t{t}"] for t in HORIZONS]
    out.append(
        (
            "p-values, diffusion centrality at common T = 2..10",
            f"{min(pvalues):.2f} to {max(pvalues):.2f}",
        )
    )
    base = ols(d, []).rsquared
    for t in (4, 6, 8):
        for suffix, run in [("", "seed 1"), ("_s2", "seed 2")]:
            fit = ols(d, [f"cc_t{t}{suffix}"])
            out.append(
                (
                    f"Communication at common T = {t} ({run}): coef (SE), ΔR²",
                    f"{cell(fit, f'cc_t{t}{suffix}')}, " f"{fit.rsquared - base:+.4f}",
                )
            )
    for label, col in [
        ("communication", "communication_centrality_leader"),
        ("diffusion", "diffusion_centrality_leader"),
    ]:
        fit = ols(d, [col])
        out.append(
            (
                f"Take-up points per SD of {label} (paper's specification)",
                f"{100 * fit.params[col] * d[col].std():.1f}",
            )
        )
    for col in ["dc_own_relative", "eigenvector_relative"]:
        fit = ols(d, [col, "trimesters"])
        out.append(
            (
                f"Take-up points per SD of {col} (+ exposure)",
                f"{100 * fit.params[col] * d[col].std():.1f}",
            )
        )
    ev = d.eigenvector_centrality_leader
    out.append(
        (
            "corr(eigenvector centrality, 1/sqrt(giant-component size))",
            f"{ev.corr(1 / np.sqrt(d.households)):.3f}",
        )
    )
    out.append(
        (
            "corr(eigenvector centrality, 1/sqrt(numHH))",
            f"{ev.corr(1 / np.sqrt(d.numHH)):.3f}",
        )
    )
    return out


def main():
    d = load()
    lines = [
        "# Regressions in the note",
        "",
        "OLS, N = 43, the paper's five controls in every row. HC1 standard errors "
        "with t(n - k) p-values, as Stata reports `robust`. Rows without a stated T "
        "use the authors' series. LOO RMSE: root mean squared error, in points of "
        "take-up, predicting each village from the other 42.",
        "",
        *main_table(d),
        "",
        "## Sensitivity: small-sample errors and single villages",
        "",
        "For rows with exposure, p and coefficients refer to the centrality "
        "measure; for 'Exposure only', to exposure.",
        "",
        *sensitivity_table(d),
        "",
        "## Numbers quoted in the text",
        "",
        "| Quantity | Value |",
        "|---|---|",
        *[f"| {a} | {b} |" for a, b in text_numbers(d)],
    ]
    (TABS / "regressions.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
