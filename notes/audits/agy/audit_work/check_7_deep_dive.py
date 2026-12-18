"""Deep-dive follow-up checks on seed-inclusion bias, betweenness, CC*N, T dummies, village 20, panel.dta, HC3, and placebo."""

from pathlib import Path
import numpy as np
import pandas as pd
import scipy.io as sio
from scipy import stats
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "datav4.0"
STATA_DATA = RAW / "Stata Replication" / "data"
NETS = RAW / "Matlab Replication" / "India Networks"
DERIVED = ROOT / "data" / "derived"

VILLS = [1, 2, 3, 4, 6, 9, 12, 15, 19, 20, 21, 23, 24, 25, 29, 31, 32, 33, 36,
         39, 42, 43, 45, 46, 47, 48, 50, 51, 52, 55, 57, 59, 60, 62, 64, 65,
         67, 68, 70, 71, 72, 73, 75]
TMONTHS = [31, 35, 15, 35, 13, 2, 32, 5, 31, 35, 31, 29, 19, 22, 25, 25, 23, 23,
           24, 25, 26, 24, 17, 16, 17, 13, 19, 20, 20, 19, 22, 14, 12, 15, 10,
           19, 18, 18, 19, 19, 19, 17, 17]
CONTROLS = ["numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders"]


def fit_ols(df, cols, cov_type="HC1", use_t=True, ycol="mf"):
    X = sm.add_constant(df[list(cols)])
    return sm.OLS(df[ycol], X).fit(cov_type=cov_type, use_t=use_t)


def main():
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta").astype({"village": int, "numHH": float})
    cent = pd.read_csv(DERIVED / "centralities.csv")
    comm = pd.read_csv(DERIVED / "communication.csv")
    comm_audit = pd.read_csv(ROOT / "audit_work" / "comm_audit.csv")
    d = cs.merge(cent, on="village").merge(comm, on="village").merge(
        comm_audit[["v", "all_N_own", "excl_seed_Nm1_own", "excl_seed_N_own", "non_leaders_own", "mean_p_seed_over_N"]],
        left_on="village", right_on="v"
    )

    # 1. Statistical test of seed-inclusion bias in communication.py
    print("=" * 76)
    print("1. SEED-INCLUSION BIAS TEST IN scripts/communication.py")
    print("=" * 76)
    gap_repo = d["cc_own_t"] - d["communication_centrality_leader"]
    gap_audit = d["all_N_own"] - d["communication_centrality_leader"]
    gap_excl = d["excl_seed_Nm1_own"] - d["communication_centrality_leader"]
    t_repo, p_repo = stats.ttest_1samp(gap_repo, 0.0)
    t_audit, p_audit = stats.ttest_1samp(gap_audit, 0.0)
    t_excl, p_excl = stats.ttest_1samp(gap_excl, 0.0)
    print(f"  repo (all_N) - auth:  mean={gap_repo.mean():+.6f}, t={t_repo:+.3f}, p={p_repo:.6f}")
    print(f"  audit (all_N) - auth: mean={gap_audit.mean():+.6f}, t={t_audit:+.3f}, p={p_audit:.6f}")
    print(f"  audit (excl_seed_Nm1) - auth: mean={gap_excl.mean():+.6f}, t={t_excl:+.3f}, p={p_excl:.6f}")
    reg_bias = sm.OLS(gap_repo, sm.add_constant(d["mean_p_seed_over_N"])).fit()
    print(f"  OLS (repo - auth) ~ mean(p_seed/N): intercept={reg_bias.params.iloc[0]:+.6f} (p={reg_bias.pvalues.iloc[0]:.4f}), slope={reg_bias.params.iloc[1]:+.3f} (SE={reg_bias.bse.iloc[1]:.3f}, p={reg_bias.pvalues.iloc[1]:.4f}), R2={reg_bias.rsquared:.3f}")
    # Also check villages with T <= 5 (where Monte Carlo variance is tiny!)
    small_t = d[d["trimesters"] <= 5]
    print(f"  For T <= 5 (n={len(small_t)}):")
    print(f"    repo - auth:          mean={(small_t['cc_own_t']-small_t['communication_centrality_leader']).mean():+.6f}, RMSE={np.sqrt(((small_t['cc_own_t']-small_t['communication_centrality_leader'])**2).mean()):.6f}")
    print(f"    excl_seed_Nm1 - auth: mean={(small_t['excl_seed_Nm1_own']-small_t['communication_centrality_leader']).mean():+.6f}, RMSE={np.sqrt(((small_t['excl_seed_Nm1_own']-small_t['communication_centrality_leader'])**2).mean()):.6f}")
    print(f"    mean(p_seed/N) for T<=5: {small_t['mean_p_seed_over_N'].mean():.6f}")

    # 2. Why is CC at common T=6 negative? Check CC_t6 * N_giant (expected count, not fraction!)
    print("\n" + "=" * 76)
    print("2. WHY IS COMMON-T COMMUNICATION CENTRALITY NEGATIVE? (FRACTION vs COUNT)")
    print("=" * 76)
    d["cc_t6_count"] = d["cc_t6"] * d["households"]
    d["cc_own_count"] = d["communication_centrality_leader"] * d["households"]
    d["inv_N"] = 1.0 / d["households"]
    for col in ["cc_t6", "cc_t6_count", "dc_t6", "dc_common_relative", "eigenvector_centrality_leader", "eigenvector_relative", "between_centrality_leader"]:
        print(
            f"  {col:30s}: corr(mf)={d[col].corr(d['mf']):+.3f}, "
            f"corr(numHH)={d[col].corr(d['numHH']):+.3f}, "
            f"corr(1/N)={d[col].corr(d['inv_N']):+.3f}, "
            f"corr(T)={d[col].corr(d['trimesters']):+.3f}"
        )
    print("\n  Regressions with cc_t6_count (= cc_t6 * N_giant):")
    for label, cols in [
        ("cc_t6 (fraction) + controls", ["cc_t6"] + CONTROLS),
        ("cc_t6 (fraction) + T + controls", ["cc_t6", "trimesters"] + CONTROLS),
        ("cc_t6_count + controls", ["cc_t6_count"] + CONTROLS),
        ("cc_t6_count + T + controls", ["cc_t6_count", "trimesters"] + CONTROLS),
        ("cc_t6 + 1/N + controls", ["cc_t6", "inv_N"] + CONTROLS),
        ("cc_t6 + 1/N + T + controls", ["cc_t6", "inv_N", "trimesters"] + CONTROLS),
    ]:
        f = fit_ols(d, cols)
        c0 = cols[0]
        print(f"    {label:35s}: b={f.params[c0]:+8.4f} (SE={f.bse[c0]:.4f}, pt={f.pvalues[c0]:.3f}), R2={f.rsquared:.3f}, AdjR2={f.rsquared_adj:.3f}")

    # 3. Nonparametric T fixed effects (dummies for every integer value of T = 2..10)!
    print("\n" + "=" * 76)
    print("3. NONPARAMETRIC TRIMESTER DUMMIES (FULL T FIXED EFFECTS, 8 DUMMIES)")
    print("=" * 76)
    t_dummies = pd.get_dummies(d["trimesters"], prefix="T", drop_first=True, dtype=float)
    d_td = pd.concat([d, t_dummies], axis=1)
    td_cols = list(t_dummies.columns)
    print("  T value counts:", dict(d["trimesters"].value_counts().sort_index()))
    f_td_base = fit_ols(d_td, td_cols + CONTROLS)
    print(f"  T dummies + controls only: R2={f_td_base.rsquared:.3f}, AdjR2={f_td_base.rsquared_adj:.3f} (df_resid={int(f_td_base.df_resid)})")
    for col in [
        "communication_centrality_leader",
        "diffusion_centrality_leader",
        "eigenvector_centrality_leader",
        "between_centrality_leader",
        "dc_own_relative",
        "dc_common_relative",
        "eigenvector_relative",
        "dc_t6",
        "cc_t6",
    ]:
        f = fit_ols(d_td, [col] + td_cols + CONTROLS)
        f3 = fit_ols(d_td, [col] + td_cols + CONTROLS, cov_type="HC3")
        print(f"  {col:33s}: b={f.params[col]:+7.3f} (HC1={f.bse[col]:.3f}, pt={f.pvalues[col]:.3f}; HC3={f3.bse[col]:.3f}, pt3={f3.pvalues[col]:.3f}) | R2={f.rsquared:.3f} Adj={f.rsquared_adj:.3f}")

    # 4. Inspect betweenness centrality (why did it beat eigenvector?)
    print("\n" + "=" * 76)
    print("4. BETWEENNESS CENTRALITY AUDIT")
    print("=" * 76)
    for label, sub in [("All 43", d), ("Drop v=9 (2m)", d[d["months"] > 2]), ("Drop v=20", d[d["village"] != 20])]:
        f0 = fit_ols(sub, ["between_centrality_leader"] + CONTROLS)
        fT = fit_ols(sub, ["between_centrality_leader", "trimesters"] + CONTROLS)
        fT3 = fit_ols(sub, ["between_centrality_leader", "trimesters"] + CONTROLS, cov_type="HC3")
        print(
            f"  {label:15s}: alone b={f0.params['between_centrality_leader']:.3f} ({f0.bse['between_centrality_leader']:.3f}, p={f0.pvalues['between_centrality_leader']:.3f}, R2={f0.rsquared:.3f}) | "
            f"+T b={fT.params['between_centrality_leader']:.3f} (HC1={fT.bse['between_centrality_leader']:.3f}, p={fT.pvalues['between_centrality_leader']:.3f}; HC3={fT3.bse['between_centrality_leader']:.3f}, p3={fT3.pvalues['between_centrality_leader']:.3f}, R2={fT.rsquared:.3f}, Adj={fT.rsquared_adj:.3f})"
        )
    # Leave-one-out for betweenness + T
    b_loo = [(v, fit_ols(d[d["village"] != v], ["between_centrality_leader", "trimesters"] + CONTROLS).pvalues["between_centrality_leader"]) for v in d["village"]]
    vmax, pmax = max(b_loo, key=lambda x: x[1])
    print(f"  Betweenness + T LOO max p_t = {pmax:.4f} (dropping v={vmax})")
    print(f"  corr(betweenness, T) = {d['between_centrality_leader'].corr(d['trimesters']):+.3f}, corr(betweenness, 1/N) = {d['between_centrality_leader'].corr(d['inv_N']):+.3f}, corr(betweenness, numHH) = {d['between_centrality_leader'].corr(d['numHH']):+.3f}")

    # 5. Inspect influential villages (v=9, v=15, v=20, v=21, etc.)
    print("\n" + "=" * 76)
    print("5. INFLUENTIAL VILLAGES & HC3 COMPARISON")
    print("=" * 76)
    f_evT = fit_ols(d, ["eigenvector_centrality_leader", "trimesters"] + CONTROLS)
    infl = f_evT.get_influence()
    d["hat_evT"] = infl.hat_matrix_diag
    d["cooks_evT"] = infl.cooks_distance[0]
    print("  Top 8 villages by Cook's D in (Eigenvector + exposure):")
    print(d.sort_values("cooks_evT", ascending=False).head(8)[
        ["village", "months", "trimesters", "numHH", "mf", "eigenvector_centrality_leader", "eigenvector_relative", "dc_own_relative", "hat_evT", "cooks_evT"]
    ].to_string(index=False))

    print("\n  HC1 vs HC2 vs HC3 p-values (Student-t df=N-k) for headline specs:")
    for label, cols, target in [
        ("Comm (paper)", ["communication_centrality_leader"] + CONTROLS, "communication_centrality_leader"),
        ("Diff (paper)", ["diffusion_centrality_leader"] + CONTROLS, "diffusion_centrality_leader"),
        ("Exposure only", ["trimesters"] + CONTROLS, "trimesters"),
        ("EV + T (ev)", ["eigenvector_centrality_leader", "trimesters"] + CONTROLS, "eigenvector_centrality_leader"),
        ("EV + T (T)", ["eigenvector_centrality_leader", "trimesters"] + CONTROLS, "trimesters"),
        ("DC_own_rel + T (dc)", ["dc_own_relative", "trimesters"] + CONTROLS, "dc_own_relative"),
        ("DC_t6_rel + T (dc)", ["dc_common_relative", "trimesters"] + CONTROLS, "dc_common_relative"),
        ("EV_rel + T (ev)", ["eigenvector_relative", "trimesters"] + CONTROLS, "eigenvector_relative"),
        ("Between + T (betw)", ["between_centrality_leader", "trimesters"] + CONTROLS, "between_centrality_leader"),
    ]:
        f1 = fit_ols(d, cols, "HC1", True)
        f2 = fit_ols(d, cols, "HC2", True)
        f3 = fit_ols(d, cols, "HC3", True)
        print(f"  {label:22s}: b={f1.params[target]:+.3f} | HC1={f1.bse[target]:.3f} (p={f1.pvalues[target]:.3f}) | HC2={f2.bse[target]:.3f} (p={f2.pvalues[target]:.3f}) | HC3={f3.bse[target]:.3f} (p={f3.pvalues[target]:.3f})")

    # 6. Check panel.dta final period dynamicMF_empirical vs cross_sectional.dta mf
    print("\n" + "=" * 76)
    print("6. PANEL.DTA VERIFICATION (dynamicMF_empirical at max t vs cross_sectional mf)")
    print("=" * 76)
    panel = pd.read_stata(STATA_DATA / "panel.dta").astype({"village": int})
    p_last = panel.sort_values(["village", "t"]).groupby("village").last().reset_index()
    p_m = p_last.merge(cs[["village", "mf"]], on="village")
    p_m["diff"] = p_m["dynamicMF_empirical"] - p_m["mf"]
    print(f"  Max |panel last dynamicMF_empirical - cs.mf| = {p_m['diff'].abs().max():.6f}, corr = {p_m['dynamicMF_empirical'].corr(p_m['mf']):.6f}")
    print("  Check dynamicMF_empirical at t=0:", panel[panel["t"] == 0]["dynamicMF_empirical"].describe().to_dict())
    print("  Check dynamicMF_empirical at t=1:", panel[panel["t"] == 1]["dynamicMF_empirical"].describe().to_dict())
    print("  Check dynamicMF_empirical missingness by t:")
    print(panel.groupby("t")["dynamicMF_empirical"].agg(["count", lambda s: s.isna().sum(), "mean"]).rename(columns={"<lambda_0>": "n_na"}))

    # 7. Exact reproduction of repo's placebo_t.csv vs corrected critical value
    print("\n" + "=" * 76)
    print("7. REPO placebo_t.csv EXACT CHECK")
    print("=" * 76)
    pt = pd.read_csv(DERIVED / "placebo_t.csv")["t"].to_numpy()
    tcrit_41 = stats.t.ppf(0.975, df=41)
    print(f"  N draws in placebo_t.csv: {len(pt)}")
    print(f"  share t > 1.96 (repo one-sided z):     {np.mean(pt > 1.96):.4f} ({np.mean(pt > 1.96)*100:.1f}%)")
    print(f"  share |t| > 1.96 (two-sided z):        {np.mean(np.abs(pt) > 1.96):.4f}")
    print(f"  share |t| > t_0.975,41={tcrit_41:.4f} (Stata): {np.mean(np.abs(pt) > tcrit_41):.4f} ({np.mean(np.abs(pt) > tcrit_41)*100:.1f}%)")
    print(f"  median t: {np.median(pt):.4f}, percentile of 3.022: {100*np.mean(pt < 3.0218):.2f}th")

    # 8. Out-of-sample Leave-One-Out CV R^2 comparison of models!
    print("\n" + "=" * 76)
    print("8. LEAVE-ONE-OUT CROSS-VALIDATED R^2 (OVERFITTING CHECK WITH N=43)")
    print("=" * 76)
    y = d["mf"].to_numpy()
    sst = np.sum((y - y.mean()) ** 2)
    for label, cols in [
        ("Controls only", CONTROLS),
        ("Comm (own T)", ["communication_centrality_leader"] + CONTROLS),
        ("Diff (own T)", ["diffusion_centrality_leader"] + CONTROLS),
        ("Exposure only (T)", ["trimesters"] + CONTROLS),
        ("Exposure only (months)", ["months"] + CONTROLS),
        ("EV + T", ["eigenvector_centrality_leader", "trimesters"] + CONTROLS),
        ("Betweenness + T", ["between_centrality_leader", "trimesters"] + CONTROLS),
        ("DC_own_rel + T", ["dc_own_relative", "trimesters"] + CONTROLS),
        ("DC_t6_rel + T", ["dc_common_relative", "trimesters"] + CONTROLS),
        ("EV_rel + T", ["eigenvector_relative", "trimesters"] + CONTROLS),
        ("Comm + T", ["communication_centrality_leader", "trimesters"] + CONTROLS),
        ("Diff + T", ["diffusion_centrality_leader", "trimesters"] + CONTROLS),
        ("CC_t6 (no T)", ["cc_t6"] + CONTROLS),
        ("DC_t6 (no T)", ["dc_t6"] + CONTROLS),
        ("Paper Table 3 Col 3", ["communication_centrality_leader", "degree_leader", "eigenvector_centrality_leader", "between_centrality_leader", "bonacich_centrality_leader", "decay_centrality_leader", "closeness_centrality_leader"] + CONTROLS),
        ("Paper Table 3 Col 4", ["diffusion_centrality_leader", "degree_leader", "eigenvector_centrality_leader", "between_centrality_leader", "bonacich_centrality_leader", "decay_centrality_leader", "closeness_centrality_leader"] + CONTROLS),
    ]:
        X = sm.add_constant(d[cols]).to_numpy()
        fit = sm.OLS(y, X).fit()
        h = fit.get_influence().hat_matrix_diag
        loo_resid = fit.resid / (1.0 - h)
        loo_r2 = 1.0 - np.sum(loo_resid ** 2) / sst
        print(f"  {label:24s} (k={X.shape[1]:2d}): R2={fit.rsquared:.3f}, AdjR2={fit.rsquared_adj:.3f}, LOO_R2={loo_r2:+.3f}")


if __name__ == "__main__":
    main()
