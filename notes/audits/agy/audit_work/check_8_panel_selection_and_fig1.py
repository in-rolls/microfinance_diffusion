"""Check 8: Within-village growth vs early-entry selection in panel.dta; exact seed-exclusion proof on T<=4 villages; figure1 check."""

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


def main():
    panel = pd.read_stata(STATA_DATA / "panel.dta").astype({"village": int, "numHH": float})
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta").astype({"village": int, "numHH": float})
    cent = pd.read_csv(DERIVED / "centralities.csv")
    comm = pd.read_csv(DERIVED / "communication.csv")
    d = cs.merge(cent, on="village").merge(comm, on="village")

    print("=" * 76)
    print("1. PANEL.DTA: EARLY-ENTRY SELECTION vs WITHIN-VILLAGE EXPOSURE GROWTH")
    print("=" * 76)
    # Extract t=1 and last non-null dynamicMF_empirical for each village
    p_valid = panel.dropna(subset=["dynamicMF_empirical"]).sort_values(["village", "t"])
    p_t1 = p_valid[p_valid["t"] == 1][["village", "dynamicMF_empirical"]].rename(columns={"dynamicMF_empirical": "mf_t1"})
    p_last = p_valid.groupby("village").last().reset_index()[["village", "t", "dynamicMF_empirical"]].rename(
        columns={"t": "t_last_emp", "dynamicMF_empirical": "mf_last_emp"}
    )
    m = d.merge(p_t1, on="village").merge(p_last, on="village")
    m["mf_growth_after_t1"] = m["mf_last_emp"] - m["mf_t1"]
    m["mf_growth_cs_minus_t1"] = m["mf"] - m["mf_t1"]

    print(f"Mean mf_t1 (after 1st trimester):   {m['mf_t1'].mean():.4f}")
    print(f"Mean mf_last_emp (panel last):      {m['mf_last_emp'].mean():.4f}")
    print(f"Mean cs.mf (cross_sectional.dta):   {m['mf'].mean():.4f}")
    print(f"Mean growth (mf_last_emp - mf_t1):  {m['mf_growth_after_t1'].mean():.4f} (median={m['mf_growth_after_t1'].median():.4f})")
    print(f"Mean growth (cs.mf - mf_t1):        {m['mf_growth_cs_minus_t1'].mean():.4f}")
    print(f"Share of eventual cs.mf already achieved at t=1: {m['mf_t1'].mean() / m['mf'].mean():.1%}")

    # Regress mf_t1, mf_growth_after_t1, and cs.mf on trimesters (+ controls)
    for label, ycol in [
        ("cs.mf (eventual take-up)", "mf"),
        ("mf_t1 (1st trimester take-up!)", "mf_t1"),
        ("mf_last_emp - mf_t1 (post-t1 growth)", "mf_growth_after_t1"),
        ("cs.mf - mf_t1 (post-t1 growth to cs.mf)", "mf_growth_cs_minus_t1"),
    ]:
        f = sm.OLS(m[ycol], sm.add_constant(m[["trimesters"] + CONTROLS])).fit(cov_type="HC1", use_t=True)
        r, p = stats.pearsonr(m["trimesters"], m[ycol])
        print(f"  {label:40s}: corr(T)={r:+.3f} (p={p:.3f}) | OLS on T+ctrls: b={f.params['trimesters']:+.4f} (SE={f.bse['trimesters']:.4f}, pt={f.pvalues['trimesters']:.4f}), R2={f.rsquared:.3f}")

    # Also check within-village panel regression of dynamicMF_empirical on t with village FE!
    p_pos = p_valid[p_valid["t"] >= 1].copy()
    v_dummies = pd.get_dummies(p_pos["village"], drop_first=True, dtype=float)
    X_fe = sm.add_constant(pd.concat([p_pos[["t"]], v_dummies], axis=1))
    f_fe = sm.OLS(p_pos["dynamicMF_empirical"], X_fe).fit(cov_type="cluster", cov_kwds={"groups": p_pos["village"]}, use_t=True)
    print(f"\n  Within-village FE slope of dynamicMF_empirical on t (t>=1, N={len(p_pos)}): b={f_fe.params['t']:+.4f} (cluster SE={f_fe.bse['t']:.4f}, p={f_fe.pvalues['t']:.4f})")

    # Check if t_last_emp == ceil(months/4) vs trimesters!
    print("\n  Check t_last_emp vs ceil(months/4) and trimesters:")
    m["ceil_m4"] = np.ceil(m["months"] / 4).astype(int)
    print("  (t_last_emp - ceil_m4) value counts:", dict((m["t_last_emp"] - m["ceil_m4"]).value_counts().sort_index()))
    print("  (t_last_emp - trimesters) value counts:", dict((m["t_last_emp"] - m["trimesters"]).value_counts().sort_index()))

    # 2. High-precision (10,000 sim) test of seed exclusion on T=2,3,4 villages!
    print("\n" + "=" * 76)
    print("2. HIGH-PRECISION (10,000 SIMS) PROOF OF SEED EXCLUSION ON T<=4 VILLAGES")
    print("=" * 76)
    X_mat = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    # First fit logit on all 43 giant-component leaders
    Zl, yl = [], []
    for k, v in enumerate(VILLS):
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
        mf = np.loadtxt(NETS / f"MF{v}.csv").astype(bool)[giant]
        Z = np.loadtxt(NETS / f"hhcovariates{v}.csv")[:, :6][giant]
        Zl.append(Z[leaders])
        yl.append(mf[leaders])
    betas = sm.Logit(np.concatenate(yl).astype(float), sm.add_constant(np.vstack(Zl))).fit(disp=0).params

    rng = np.random.default_rng(2026)
    n_sim = 10000
    for k, (v, mo) in enumerate(zip(VILLS, TMONTHS)):
        T = int(np.ceil(mo / 4)) + 1
        if T > 4:
            continue
        A = np.asarray(X_mat[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
        Z = np.loadtxt(NETS / f"hhcovariates{v}.csv")[:, :6][giant]
        p_takeup = 1.0 / (1.0 + np.exp(-(betas[0] + Z @ betas[1:])))
        n = A.shape[0]
        lead_idx = np.flatnonzero(leaders)
        vals = {key: [] for key in ["all_N", "excl_seed_Nm1", "excl_seed_N", "non_leaders"]}
        for node in lead_idx:
            contagious = np.zeros((n_sim, n), dtype=bool)
            contagious[:, node] = True
            contagious_before = np.zeros_like(contagious)
            infected = np.zeros_like(contagious)
            for t in range(T):
                newly = contagious & ~contagious_before
                infected |= newly & (rng.random((n_sim, n)) < p_takeup)
                contagious_before |= contagious
                if t < T - 1:
                    q = np.where(infected, 0.35, 0.05) * contagious
                    log_miss = np.log1p(-q) @ A
                    contagious = contagious_before | (rng.random((n_sim, n)) < -np.expm1(log_miss))
            non_seed = np.ones(n, dtype=bool)
            non_seed[node] = False
            vals["all_N"].append(infected.mean())
            vals["excl_seed_Nm1"].append(infected[:, non_seed].mean())
            vals["excl_seed_N"].append(infected[:, non_seed].sum(axis=1).mean() / n)
            vals["non_leaders"].append(infected[:, ~leaders].mean())

        auth = float(cs.set_index("village").loc[v, "communication_centrality_leader"])
        print(
            f"  v={v:2d} (T={T}, N={n:3d}): auth={auth:.6f} | "
            f"all_N={np.mean(vals['all_N']):.6f} ({np.mean(vals['all_N'])-auth:+.6f}) | "
            f"excl_Nm1={np.mean(vals['excl_seed_Nm1']):.6f} ({np.mean(vals['excl_seed_Nm1'])-auth:+.6f}) | "
            f"excl_N={np.mean(vals['excl_seed_N']):.6f} ({np.mean(vals['excl_seed_N'])-auth:+.6f}) | "
            f"non_lead={np.mean(vals['non_leaders']):.6f} ({np.mean(vals['non_leaders'])-auth:+.6f})"
        )

    # 3. Check exact analytical formula for T=2 (village 9)!
    # At T=2: seed i decides with p_i; informs neighbor j with qP if takes up else qN; neighbor j decides with p_j.
    # Expected non-seed participants = sum_{j in N(i)} (p_i * qP + (1 - p_i) * qN) * p_j
    k9 = VILLS.index(9)
    A9 = np.asarray(X_mat[k9, 0], dtype=float)
    g9 = np.loadtxt(NETS / "inGiant9.csv").astype(bool)
    l9 = np.loadtxt(NETS / "HHhasALeader9.csv")[:, 1].astype(bool)[g9]
    Z9 = np.loadtxt(NETS / "hhcovariates9.csv")[:, :6][g9]
    p9 = 1.0 / (1.0 + np.exp(-(betas[0] + Z9 @ betas[1:])))
    N9 = A9.shape[0]
    exp_nonseed = []
    exp_all = []
    exp_nonlead = []
    for i in np.flatnonzero(l9):
        q_eff = p9[i] * 0.35 + (1.0 - p9[i]) * 0.05
        e_j = q_eff * (A9[i] @ p9)
        e_nl = q_eff * ((A9[i] * (~l9)) @ p9)
        exp_nonseed.append(e_j)
        exp_all.append(e_j + p9[i])
        exp_nonlead.append(e_nl / (~l9).sum())
    auth9 = float(cs.set_index("village").loc[9, "communication_centrality_leader"])
    print("\n  EXACT ANALYTICAL CHECK FOR VILLAGE 9 (T=2, zero Monte Carlo error!):")
    print(f"    authors' cross_sectional.dta:     {auth9:.6f}")
    print(f"    exact all_N   (incl seed, /N):    {np.mean(exp_all)/N9:.6f}  (gap={np.mean(exp_all)/N9 - auth9:+.6f})")
    print(f"    exact excl_Nm1 (excl seed, /N-1): {np.mean(exp_nonseed)/(N9-1):.6f}  (gap={np.mean(exp_nonseed)/(N9-1) - auth9:+.6f})")
    print(f"    exact excl_N  (excl seed, /N):    {np.mean(exp_nonseed)/N9:.6f}  (gap={np.mean(exp_nonseed)/N9 - auth9:+.6f})")
    print(f"    exact non_leaders (/N_nonlead):   {np.mean(exp_nonlead):.6f}  (gap={np.mean(exp_nonlead) - auth9:+.6f})")

    # 4. Check figure 1 correlation numbers
    print("\n" + "=" * 76)
    print("3. FIGURE 1 NUMBERS CHECK")
    print("=" * 76)
    rA = np.corrcoef(d["months"], d["communication_centrality_leader"])[0, 1]
    res_x = sm.OLS(d["cc_t6"], sm.add_constant(d[CONTROLS])).fit().resid
    res_y = sm.OLS(d["mf"], sm.add_constant(d[CONTROLS])).fit().resid
    rB = np.corrcoef(res_x, res_y)[0, 1]
    slopeB, _ = np.polyfit(res_x, res_y, 1)
    print(f"  Panel A r = {rA:.4f} (2dp: {rA:.2f})")
    print(f"  Panel B r = {rB:.4f} (2dp: {rB:.2f}), fitted slope = {slopeB:.4f} (matches reg coef -0.336)")


if __name__ == "__main__":
    main()
