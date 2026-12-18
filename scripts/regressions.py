"""Village-level regressions behind the note, each beside the value the note prints.

Every regression is OLS of non-leader take-up (mf) on a centrality measure and
the paper's five controls, with HC1 standard errors (Stata's `robust`), N = 43,
as in the authors' makeScienceTable3.do.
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


def ols(data, regressors, controls=CONTROLS):
    x = sm.add_constant(data[list(regressors) + list(controls)])
    return sm.OLS(data["mf"], x).fit(cov_type="HC1")


def cell(fit, name):
    return f"{fit.params[name]:.3f} ({fit.bse[name]:.3f})"


def main_table(d):
    specs = [
        ("Controls only", None, False),
        ("Communication centrality", "communication_centrality_leader", False),
        ("Diffusion centrality", "diffusion_centrality_leader", False),
        ("Eigenvector centrality", "eigenvector_centrality_leader", False),
        ("Degree", "degree_leader", False),
        ("Exposure only", None, True),
        ("Communication + exposure", "communication_centrality_leader", True),
        ("Diffusion + exposure", "diffusion_centrality_leader", True),
        ("Eigenvector + exposure", "eigenvector_centrality_leader", True),
        (
            f"Communication at a common horizon of {COMMON_T} (simulated)",
            f"cc_t{COMMON_T}",
            False,
        ),
        (f"Diffusion at a common horizon of {COMMON_T}", f"dc_t{COMMON_T}", False),
        ("Diffusion relative to village mean + exposure", "dc_own_relative", True),
        (
            "Eigenvector relative to village mean + exposure",
            "eigenvector_relative",
            True,
        ),
    ]
    lines = [
        "| Specification | Centrality coef. (SE) | Trimesters of exposure (SE) | R² |",
        "|---|---|---|---|",
    ]
    for label, measure, exposure in specs:
        regressors = [m for m in [measure, "trimesters" if exposure else None] if m]
        fit = ols(d, regressors)
        lines.append(
            f"| {label} | {cell(fit, measure) if measure else ''} | "
            f"{cell(fit, 'trimesters') if exposure else ''} | {fit.rsquared:.3f} |"
        )
    return lines


def text_claims(d):
    """Numbers quoted in the note's prose: (claim, note's value, ours)."""
    out = []

    def r2_of(y, x):
        return sm.OLS(y, sm.add_constant(x)).fit().rsquared

    log_t = np.log(d.trimesters)

    out.append(
        (
            "R² of log communication centrality on log T",
            "0.82",
            f"{r2_of(np.log(d.communication_centrality_leader), log_t):.3f}",
        )
    )
    out.append(
        (
            "R² of log diffusion centrality on log T",
            "0.85",
            f"{r2_of(np.log(d.diffusion_centrality_leader), log_t):.3f}",
        )
    )
    out.append(
        (
            "corr(communication centrality, months)",
            "0.83",
            f"{d.communication_centrality_leader.corr(d.months):.3f}",
        )
    )
    out.append(
        (
            "corr(diffusion centrality, T)",
            "0.92",
            f"{d.diffusion_centrality_leader.corr(d.trimesters):.3f}",
        )
    )
    out.append(("Mean take-up", "18.5%", f"{d.mf.mean():.1%}"))

    months = ols(d, ["months"])
    out.append(
        (
            "Exposure in months instead of trimesters: coef, R²",
            "n/a",
            f"{cell(months, 'months')}, R² {months.rsquared:.3f}",
        )
    )

    pvalues = [ols(d, [f"dc_t{t}"]).pvalues[f"dc_t{t}"] for t in HORIZONS]
    out.append(
        (
            "p-values, diffusion centrality at common T = 2..10",
            "0.35 to 0.43",
            f"{min(pvalues):.2f} to {max(pvalues):.2f}",
        )
    )

    base = ols(d, []).rsquared
    for t in (4, 6, 8):
        fit = ols(d, [f"cc_t{t}"])
        out.append(
            (
                f"Simulated communication at common T = {t}: coef (SE), ΔR²",
                "negative, ≤ 0.005",
                f"{cell(fit, f'cc_t{t}')}, {fit.rsquared - base:+.3f}",
            )
        )
    out.append(
        (
            "corr(simulated communication at own T, authors' series)",
            "0.99",
            f"{d.cc_own_t.corr(d.communication_centrality_leader):.3f}",
        )
    )

    for label, col in [
        ("communication", "communication_centrality_leader"),
        ("diffusion", "diffusion_centrality_leader"),
    ]:
        fit = ols(d, [col])
        effect = 100 * fit.params[col] * d[col].std()
        out.append(
            (
                f"Points of take-up per SD of {label} (paper spec)",
                "3.5 to 3.9",
                f"{effect:.1f}",
            )
        )
    for col in ["dc_own_relative", "eigenvector_relative", "dc_common_relative"]:
        fit = ols(d, [col, "trimesters"])
        out.append(
            (
                f"Points per SD of {col} (+ exposure)",
                "about 2",
                f"{100 * fit.params[col] * d[col].std():.1f} " f"[{cell(fit, col)}]",
            )
        )

    out.append(
        (
            "corr(leaders' eigenvector centrality, 1/sqrt(households))",
            "0.76",
            f"{d.eigenvector_centrality_leader.corr(1 / np.sqrt(d.households)):.3f}",
        )
    )

    trimmed = d[d.months > 2]
    fits = {
        m: ols(trimmed, [c])
        for m, c in [
            ("comm", "communication_centrality_leader"),
            ("comm6", f"cc_t{COMMON_T}"),
            ("eig+T", "eigenvector_centrality_leader"),
        ]
    }
    fits["eig+T"] = ols(trimmed, ["eigenvector_centrality_leader", "trimesters"])
    out.append(
        (
            "Drop the 2-month village: communication (R²)",
            "unchanged",
            f"{cell(fits['comm'], 'communication_centrality_leader')} "
            f"({fits['comm'].rsquared:.3f})",
        )
    )
    out.append(
        (
            f"Drop the 2-month village: communication at T = {COMMON_T}",
            "unchanged",
            cell(fits["comm6"], f"cc_t{COMMON_T}"),
        )
    )
    out.append(
        (
            "Drop the 2-month village: eigenvector + exposure R²",
            "unchanged",
            f"{fits['eig+T'].rsquared:.3f}",
        )
    )
    return out


def main():
    d = load()
    claims = text_claims(d)
    lines = [
        "# Regressions in the note",
        "",
        "OLS, HC1 standard errors, N = 43, the paper's five controls in every row.",
        "Communication and diffusion centrality rows use the authors' series.",
        "",
        *main_table(d),
        "",
        "## Numbers quoted in the text",
        "",
        "| Claim | Note | Recomputed |",
        "|---|---|---|",
        *[f"| {a} | {b} | {c} |" for a, b, c in claims],
    ]
    (TABS / "regressions.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
