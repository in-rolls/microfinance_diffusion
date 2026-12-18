"""Independent audit for Check 5 (all numbers in note.md) and Check 6 (reasoning & stress tests)."""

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
STD_CENTS = [
    "degree_leader",
    "eigenvector_centrality_leader",
    "between_centrality_leader",
    "bonacich_centrality_leader",
    "decay_centrality_leader",
    "closeness_centrality_leader",
]


def dc_vec(A, q, T):
    v = np.ones(A.shape[0], dtype=float)
    total = np.zeros(A.shape[0], dtype=float)
    for _ in range(T):
        v = q * (A @ v)
        total += v
    return total


def build_independent_dataset():
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta").astype({"village": int, "numHH": float})
    X = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    rows = []
    for k, (v, m) in enumerate(zip(VILLS, TMONTHS)):
        A = np.asarray(X[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
        evals, evecs = np.linalg.eigh(A)
        lam1 = evals[-1]
        q = 1.0 / lam1
        ev = np.abs(evecs[:, -1])
        T = int(np.ceil(m / 4)) + 1
        row = {
            "village": v,
            "months": m,
            "trimesters": T,
            "ceil_m4": int(np.ceil(m / 4)),
            "n_giant": A.shape[0],
            "n_all": len(giant),
            "n_leaders_giant": int(leaders.sum()),
            "lam1": lam1,
            "ev_mine": ev[leaders].mean(),
            "ev_rel": ev[leaders].mean() / ev.mean(),
            "ev_l1": (ev / ev.sum())[leaders].mean(),
            "ev_maxnorm": (ev / ev.max())[leaders].mean(),
        }
        for t in range(1, 12):
            dc = dc_vec(A, q, t)
            row[f"dc_t{t}"] = dc[leaders].mean()
            row[f"dc_t{t}_rel"] = dc[leaders].mean() / dc.mean()
            row[f"dc_t{t}_diff"] = dc[leaders].mean() - dc.mean()
            if t == T:
                row["dc_own"] = dc[leaders].mean()
                row["dc_own_rel"] = dc[leaders].mean() / dc.mean()
                row["dc_own_mean"] = dc.mean()
        rows.append(row)
    df = cs.merge(pd.DataFrame(rows), on="village", validate="1:1")
    # Also merge repo's derived communication.csv ONLY to verify exact numbers printed in note.md
    repo_comm = pd.read_csv(DERIVED / "communication.csv")
    df = df.merge(repo_comm, on="village", validate="1:1")
    return df


def fit_ols(df, cols, cov_type="HC1", use_t=True, ycol="mf"):
    X = sm.add_constant(df[list(cols)])
    return sm.OLS(df[ycol], X).fit(cov_type=cov_type, use_t=use_t)


def check_5_all_note_numbers(d):
    print("=" * 76)
    print("CHECK 5: INDEPENDENT RECOMPUTATION OF EVERY NUMBER IN notes/note.md")
    print("=" * 76)

    # 1. Variance explained in logs
    r2_log_cc_log_t = sm.OLS(np.log(d["communication_centrality_leader"]), sm.add_constant(np.log(d["trimesters"]))).fit().rsquared
    r2_log_dc_log_t = sm.OLS(np.log(d["diffusion_centrality_leader"]), sm.add_constant(np.log(d["trimesters"]))).fit().rsquared
    r2_log_cc_t = sm.OLS(np.log(d["communication_centrality_leader"]), sm.add_constant(d["trimesters"])).fit().rsquared
    r2_log_dc_t = sm.OLS(np.log(d["diffusion_centrality_leader"]), sm.add_constant(d["trimesters"])).fit().rsquared
    r2_log_cc_log_m = sm.OLS(np.log(d["communication_centrality_leader"]), sm.add_constant(np.log(d["months"]))).fit().rsquared
    r2_log_dc_log_m = sm.OLS(np.log(d["diffusion_centrality_leader"]), sm.add_constant(np.log(d["months"]))).fit().rsquared
    print(f"R2(log CC ~ log T): {r2_log_cc_log_t:.4f} (note: 82%)  | log CC ~ T: {r2_log_cc_t:.4f} | log CC ~ log months: {r2_log_cc_log_m:.4f}")
    print(f"R2(log DC ~ log T): {r2_log_dc_log_t:.4f} (note: 85%)  | log DC ~ T: {r2_log_dc_t:.4f} | log DC ~ log months: {r2_log_dc_log_m:.4f}")
    print(f"R2(CC ~ T):         {sm.OLS(d['communication_centrality_leader'], sm.add_constant(d['trimesters'])).fit().rsquared:.4f}")
    print(f"R2(DC ~ T):         {sm.OLS(d['diffusion_centrality_leader'], sm.add_constant(d['trimesters'])).fit().rsquared:.4f}")
    print(f"corr(CC, months):   {d['communication_centrality_leader'].corr(d['months']):.4f} (note: 0.83)")
    print(f"corr(CC, T):        {d['communication_centrality_leader'].corr(d['trimesters']):.4f}")
    print(f"corr(DC, T):        {d['diffusion_centrality_leader'].corr(d['trimesters']):.4f} (note: 0.92)")
    print(f"corr(DC, months):   {d['diffusion_centrality_leader'].corr(d['months']):.4f}")
    print(f"Mean take-up (mf):  {d['mf'].mean()*100:.4f}% (note: 18.5%)")
    print(f"Mean T:             {d['trimesters'].mean():.4f} (note/paper: 6.6); months range: {d['months'].min()}..{d['months'].max()}; T range: {d['trimesters'].min()}..{d['trimesters'].max()}")

    # 2. Main table (all 13 rows)
    print("\n--- Main Table (13 rows): coef (SE_HC1) | exp (SE_HC1) | R2 | AdjR2 | p_z | p_t | SE_HC3 ---")
    specs = [
        ("Controls only", [], None),
        ("Communication centrality", ["communication_centrality_leader"], None),
        ("Diffusion centrality", ["diffusion_centrality_leader"], None),
        ("Eigenvector centrality", ["eigenvector_centrality_leader"], None),
        ("Degree", ["degree_leader"], None),
        ("Exposure only", [], "trimesters"),
        ("Communication + exposure", ["communication_centrality_leader"], "trimesters"),
        ("Diffusion + exposure", ["diffusion_centrality_leader"], "trimesters"),
        ("Eigenvector + exposure", ["eigenvector_centrality_leader"], "trimesters"),
        ("Comm at common T=6 (repo sim)", ["cc_t6"], None),
        ("Diffusion at common T=6", ["dc_t6"], None),
        ("DC relative (own T) + exposure", ["dc_own_rel"], "trimesters"),
        ("Eigenvector relative + exposure", ["ev_rel"], "trimesters"),
    ]
    for label, mcol, ecol in specs:
        cols = mcol + ([ecol] if ecol else []) + CONTROLS
        fz = fit_ols(d, cols, "HC1", use_t=False)
        ft = fit_ols(d, cols, "HC1", use_t=True)
        f3 = fit_ols(d, cols, "HC3", use_t=True)
        m_str = f"{ft.params[mcol[0]]:6.3f} ({ft.bse[mcol[0]]:.3f}) [pz={fz.pvalues[mcol[0]]:.3f}, pt={ft.pvalues[mcol[0]]:.3f}, HC3={f3.bse[mcol[0]]:.3f}]" if mcol else "-"
        e_str = f"{ft.params[ecol]:6.3f} ({ft.bse[ecol]:.3f}) [pt={ft.pvalues[ecol]:.3f}]" if ecol else "-"
        print(f"  {label:33s} | {m_str:52s} | {e_str:28s} | R2={ft.rsquared:.3f} AdjR2={ft.rsquared_adj:.3f}")

    # 3. Common-horizon DC p-values across T = 2..10 (z vs t!)
    print("\n--- Common-horizon Diffusion Centrality (T=2..10), NO exposure ---")
    pzs, pts = [], []
    for t in range(2, 11):
        fz = fit_ols(d, [f"dc_t{t}"] + CONTROLS, "HC1", use_t=False)
        ft = fit_ols(d, [f"dc_t{t}"] + CONTROLS, "HC1", use_t=True)
        pzs.append(fz.pvalues[f"dc_t{t}"])
        pts.append(ft.pvalues[f"dc_t{t}"])
        print(f"  T={t:2d}: b={ft.params[f'dc_t{t}']:7.4f} (SE={ft.bse[f'dc_t{t}']:.4f}), R2={ft.rsquared:.4f}, p_z={fz.pvalues[f'dc_t{t}']:.4f}, p_t={ft.pvalues[f'dc_t{t}']:.4f}")
    print(f"  p_z range: {min(pzs):.4f} to {max(pzs):.4f} (note: 0.39 to 0.47)")
    print(f"  p_t range: {min(pts):.4f} to {max(pts):.4f} (Stata t(36)!)")

    # 4. Common-horizon CC at T = 4, 6, 8 (and all 2..10)
    print("\n--- Common-horizon Communication Centrality (repo sim, T=2..10), NO exposure ---")
    base_r2 = fit_ols(d, CONTROLS).rsquared
    for t in range(2, 11):
        fz = fit_ols(d, [f"cc_t{t}"] + CONTROLS, "HC1", use_t=False)
        ft = fit_ols(d, [f"cc_t{t}"] + CONTROLS, "HC1", use_t=True)
        print(f"  T={t:2d}: b={ft.params[f'cc_t{t}']:+7.3f} (SE={ft.bse[f'cc_t{t}']:.3f}), R2={ft.rsquared:.4f} (dR2={ft.rsquared-base_r2:+.4f}), p_z={fz.pvalues[f'cc_t{t}']:.3f}, p_t={ft.pvalues[f'cc_t{t}']:.3f}")

    # 5. Per-SD effects (note: ddof=1 vs ddof=0!)
    print("\n--- Per-SD effects (percentage points of take-up) ---")
    for label, col, extra in [
        ("Comm (paper)", "communication_centrality_leader", []),
        ("Diff (paper)", "diffusion_centrality_leader", []),
        ("DC own rel + T", "dc_own_rel", ["trimesters"]),
        ("EV rel + T", "ev_rel", ["trimesters"]),
        ("DC common(6) rel + T", "dc_t6_rel", ["trimesters"]),
        ("EV + T", "eigenvector_centrality_leader", ["trimesters"]),
    ]:
        ft = fit_ols(d, [col] + extra + CONTROLS)
        sd1 = d[col].std(ddof=1)
        sd0 = d[col].std(ddof=0)
        print(f"  {label:22s}: b={ft.params[col]:.4f} (SE={ft.bse[col]:.4f}), 1SD(ddof=1)={100*ft.params[col]*sd1:.2f} pp, 1SD(ddof=0)={100*ft.params[col]*sd0:.2f} pp")

    # 6. Correlation with 1/sqrt(N): n_giant vs numHH!
    print("\n--- Eigenvector correlation with 1/sqrt(N) ---")
    print(f"  corr(ev, 1/sqrt(n_giant)): {d['eigenvector_centrality_leader'].corr(1/np.sqrt(d['n_giant'])):.4f}")
    print(f"  corr(ev, 1/sqrt(numHH)):   {d['eigenvector_centrality_leader'].corr(1/np.sqrt(d['numHH'])):.4f}")
    print(f"  corr(ev, 1/sqrt(n_all)):   {d['eigenvector_centrality_leader'].corr(1/np.sqrt(d['n_all'])):.4f}")
    print(f"  Note: n_all == numHH for all villages? {(d['n_all'] == d['numHH']).all()}")

    # 7. Placebo audit: exact check of repo's placebo + corrected versions!
    print("\n--- Placebo audit (2000 draws, own T) ---")
    X_mat = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    scores, leader_means, counts = [], [], []
    for k, (v, m) in enumerate(zip(VILLS, TMONTHS)):
        A = np.asarray(X_mat[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
        q = 1.0 / np.linalg.eigvalsh(A)[-1]
        T = int(np.ceil(m / 4)) + 1
        dc = dc_vec(A, q, T)
        scores.append(dc)
        leader_means.append(dc[leaders].mean())
        counts.append(int(leaders.sum()))

    y_vec = d.set_index("village").loc[VILLS, "mf"].to_numpy()
    C_mat = d.set_index("village").loc[VILLS, CONTROLS].to_numpy()

    def get_t_nocontrols(x):
        f = sm.OLS(y_vec, sm.add_constant(x)).fit(cov_type="HC1", use_t=True)
        return f.tvalues[1], f.pvalues[1]

    def get_t_controls(x):
        f = sm.OLS(y_vec, sm.add_constant(np.column_stack([x, C_mat]))).fit(cov_type="HC1", use_t=True)
        return f.tvalues[1], f.pvalues[1]

    rng = np.random.default_rng(123456)
    n_draws = 2000
    t_nc, p_nc, t_c, p_c = [], [], [], []
    for _ in range(n_draws):
        x = np.array([rng.choice(s, size=c, replace=False).mean() for s, c in zip(scores, counts)])
        tn, pn = get_t_nocontrols(x)
        tc, pc = get_t_controls(x)
        t_nc.append(tn); p_nc.append(pn); t_c.append(tc); p_c.append(pc)
    t_nc, p_nc, t_c, p_c = map(np.array, (t_nc, p_nc, t_c, p_c))
    lt_nc, lp_nc = get_t_nocontrols(np.array(leader_means))
    lt_c, lp_c = get_t_controls(np.array(leader_means))

    tcrit_41 = stats.t.ppf(0.975, df=41)
    tcrit_36 = stats.t.ppf(0.975, df=36)
    print(f"  NO CONTROLS (df=41, t_crit={tcrit_41:.4f}):")
    print(f"    share t > 1.96 (repo one-sided z):  {np.mean(t_nc > 1.96):.3f}")
    print(f"    share |t| > t_crit (Stata 2-sided): {np.mean(np.abs(t_nc) > tcrit_41):.3f}")
    print(f"    median t = {np.median(t_nc):.3f}, leaders t = {lt_nc:.3f} (p={lp_nc:.4f}), percentile = {100*np.mean(t_nc < lt_nc):.1f}th")
    print(f"  WITH PAPER'S 5 CONTROLS (df=36, t_crit={tcrit_36:.4f}):")
    print(f"    share t > 1.96:                     {np.mean(t_c > 1.96):.3f}")
    print(f"    share |t| > t_crit (Stata 2-sided): {np.mean(np.abs(t_c) > tcrit_36):.3f}")
    print(f"    median t = {np.median(t_c):.3f}, leaders t = {lt_c:.3f} (p={lp_c:.4f}), percentile = {100*np.mean(t_c < lt_c):.1f}th")


def check_6_reasoning_stress_tests(d):
    print("\n" + "=" * 76)
    print("CHECK 6: REASONING, ALTERNATIVE SPECS, PANEL DATA, SENSITIVITY")
    print("=" * 76)

    # 6A. Apples-to-apples: common-horizon DC and CC WITH exposure!
    print("\n--- 6A. Common-horizon DC and CC WITH exposure (trimesters) ---")
    for name, col in [
        ("DC common T=2 + T", "dc_t2"),
        ("DC common T=4 + T", "dc_t4"),
        ("DC common T=6 + T", "dc_t6"),
        ("DC common T=8 + T", "dc_t8"),
        ("DC common T=10 + T", "dc_t10"),
        ("CC common T=4 + T", "cc_t4"),
        ("CC common T=6 + T", "cc_t6"),
        ("CC common T=8 + T", "cc_t8"),
        ("DC common(6) rel + T", "dc_t6_rel"),
        ("DC common(6) rel (NO T)", "dc_t6_rel"),
        ("DC own rel (NO T)", "dc_own_rel"),
        ("EV rel (NO T)", "ev_rel"),
        ("EV L1-norm + T", "ev_l1"),
        ("EV max-norm + T", "ev_maxnorm"),
    ]:
        extra = [] if "(NO T)" in name else ["trimesters"]
        ft = fit_ols(d, [col] + extra + CONTROLS, "HC1", use_t=True)
        print(f"  {name:26s}: b={ft.params[col]:+7.3f} (SE={ft.bse[col]:.3f}, pt={ft.pvalues[col]:.3f}) | R2={ft.rsquared:.3f} AdjR2={ft.rsquared_adj:.3f}")

    # 6B. ALL 6 standard centralities alone and + exposure
    print("\n--- 6B. All 6 standard centralities (alone vs + trimesters vs + months vs + log(months)) ---")
    d = d.copy()
    d["log_months"] = np.log(d["months"])
    d["log_T"] = np.log(d["trimesters"])
    for c in STD_CENTS + ["communication_centrality_leader", "diffusion_centrality_leader"]:
        f0 = fit_ols(d, [c] + CONTROLS)
        fT = fit_ols(d, [c, "trimesters"] + CONTROLS)
        fM = fit_ols(d, [c, "months"] + CONTROLS)
        fL = fit_ols(d, [c, "log_months"] + CONTROLS)
        print(
            f"  {c:33s}: "
            f"base R2={f0.rsquared:.3f} (b={f0.params[c]:+.3f}, p={f0.pvalues[c]:.3f}) | "
            f"+T R2={fT.rsquared:.3f} Adj={fT.rsquared_adj:.3f} (b={fT.params[c]:+.3f}, p={fT.pvalues[c]:.3f}) | "
            f"+M R2={fM.rsquared:.3f} (p={fM.pvalues[c]:.3f}) | "
            f"+logM R2={fL.rsquared:.3f} (p={fL.pvalues[c]:.3f})"
        )

    # 6C. Exposure functional forms alone (with controls)
    print("\n--- 6C. Exposure functional forms (with 5 controls) ---")
    d["months_sq"] = d["months"] ** 2
    d["T_sq"] = d["trimesters"] ** 2
    for label, ecols in [
        ("trimesters (ceil(m/4)+1)", ["trimesters"]),
        ("ceil(m/4)", ["ceil_m4"]),
        ("months", ["months"]),
        ("log(months)", ["log_months"]),
        ("log(trimesters)", ["log_T"]),
        ("months + months^2", ["months", "months_sq"]),
        ("T + T^2", ["trimesters", "T_sq"]),
    ]:
        ft = fit_ols(d, ecols + CONTROLS)
        b0, se0, p0 = ft.params[ecols[0]], ft.bse[ecols[0]], ft.pvalues[ecols[0]]
        print(f"  {label:28s}: b1={b0:+.4f} (SE={se0:.4f}, pt={p0:.4f}) | R2={ft.rsquared:.3f} AdjR2={ft.rsquared_adj:.3f}")

    # 6D. Table 3 Columns 3 and 4 WITH exposure (trimesters, months, log_months)
    print("\n--- 6D. Table 3 Cols 3 & 4 WITH exposure controls ---")
    for label, main_c in [("Col 3 (Comm + 6 std)", "communication_centrality_leader"),
                          ("Col 4 (Diff + 6 std)", "diffusion_centrality_leader")]:
        for exp_label, exp_col in [("No exposure (Paper)", []), ("+ trimesters", ["trimesters"]),
                                   ("+ months", ["months"]), ("+ log(months)", ["log_months"])]:
            cols = [main_c] + STD_CENTS + exp_col + CONTROLS
            ft = fit_ols(d, cols)
            e_info = f"exp={ft.params[exp_col[0]]:+.4f} ({ft.bse[exp_col[0]]:.4f}, p={ft.pvalues[exp_col[0]]:.3f})" if exp_col else ""
            print(f"  {label:22s} {exp_label:20s}: main={ft.params[main_c]:+.3f} ({ft.bse[main_c]:.3f}, p={ft.pvalues[main_c]:.3f}), eig={ft.params['eigenvector_centrality_leader']:+.3f} ({ft.bse['eigenvector_centrality_leader']:.3f}, p={ft.pvalues['eigenvector_centrality_leader']:.3f}) | {e_info} | R2={ft.rsquared:.3f} Adj={ft.rsquared_adj:.3f}")

    # 6E. Collinearity / VIF between DC/CC and trimesters/months
    print("\n--- 6E. Multicollinearity (R2 of regressing centrality on trimesters + controls) ---")
    for c in ["communication_centrality_leader", "diffusion_centrality_leader", "eigenvector_centrality_leader", "dc_own_rel", "dc_t6_rel", "dc_t6", "cc_t6"]:
        r2_c = sm.OLS(d[c], sm.add_constant(d[["trimesters"] + CONTROLS])).fit().rsquared
        vif = 1.0 / (1.0 - r2_c)
        print(f"  {c:33s}: R2 on (T + controls) = {r2_c:.4f}, VIF = {vif:.2f}, corr(c, T) = {d[c].corr(d['trimesters']):+.4f}")

    # 6F. Is exposure correlated with village characteristics or leader centrality? (Endogenous rollout check)
    print("\n--- 6F. Correlates of exposure (months) ---")
    for c in CONTROLS + ["n_giant", "eigenvector_centrality_leader", "ev_rel", "dc_t6", "dc_t6_rel", "cc_t6", "degree_leader"]:
        r, p = stats.pearsonr(d["months"], d[c])
        print(f"  corr(months, {c:30s}) = {r:+.3f} (p={p:.3f})")

    # 6G. Dropping 2-month village (v=9), 5-month village (v=15), and Leave-One-Out extremes!
    print("\n--- 6G. Sensitivity to dropping short-exposure villages (v=9: 2m; v=15: 5m) ---")
    for label, sub in [("All 43", d), ("Drop v=9 (2m, N=42)", d[d["months"] > 2]), ("Drop v=9,15 (<=5m, N=41)", d[d["months"] > 5])]:
        f_comm = fit_ols(sub, ["communication_centrality_leader"] + CONTROLS)
        f_dc = fit_ols(sub, ["diffusion_centrality_leader"] + CONTROLS)
        f_exp = fit_ols(sub, ["trimesters"] + CONTROLS)
        f_evT = fit_ols(sub, ["eigenvector_centrality_leader", "trimesters"] + CONTROLS)
        f_cc6 = fit_ols(sub, ["cc_t6"] + CONTROLS)
        f_dcr = fit_ols(sub, ["dc_own_rel", "trimesters"] + CONTROLS)
        f_evr = fit_ols(sub, ["ev_rel", "trimesters"] + CONTROLS)
        print(f"  {label}:")
        print(f"    Comm:     {f_comm.params['communication_centrality_leader']:.3f} ({f_comm.bse['communication_centrality_leader']:.3f}, p={f_comm.pvalues['communication_centrality_leader']:.3f}) R2={f_comm.rsquared:.3f}")
        print(f"    DC:       {f_dc.params['diffusion_centrality_leader']:.3f} ({f_dc.bse['diffusion_centrality_leader']:.3f}, p={f_dc.pvalues['diffusion_centrality_leader']:.3f}) R2={f_dc.rsquared:.3f}")
        print(f"    Exp only: {f_exp.params['trimesters']:.3f} ({f_exp.bse['trimesters']:.3f}, p={f_exp.pvalues['trimesters']:.3f}) R2={f_exp.rsquared:.3f}")
        print(f"    EV + T:   ev={f_evT.params['eigenvector_centrality_leader']:.3f} ({f_evT.bse['eigenvector_centrality_leader']:.3f}, p={f_evT.pvalues['eigenvector_centrality_leader']:.3f}), T={f_evT.params['trimesters']:.3f} ({f_evT.bse['trimesters']:.3f}) R2={f_evT.rsquared:.3f}")
        print(f"    CC_t6:    {f_cc6.params['cc_t6']:.3f} ({f_cc6.bse['cc_t6']:.3f}, p={f_cc6.pvalues['cc_t6']:.3f}) R2={f_cc6.rsquared:.3f}")
        print(f"    DC_rel+T: {f_dcr.params['dc_own_rel']:.3f} ({f_dcr.bse['dc_own_rel']:.3f}, p={f_dcr.pvalues['dc_own_rel']:.3f}) R2={f_dcr.rsquared:.3f}")
        print(f"    EV_rel+T: {f_evr.params['ev_rel']:.3f} ({f_evr.bse['ev_rel']:.3f}, p={f_evr.pvalues['ev_rel']:.3f}) R2={f_evr.rsquared:.3f}")

    # Leave-one-out range for key specs
    print("\n--- 6H. Leave-one-out across all 43 villages ---")
    for label, cols, target in [
        ("Exposure only", ["trimesters"] + CONTROLS, "trimesters"),
        ("EV + T (ev)", ["eigenvector_centrality_leader", "trimesters"] + CONTROLS, "eigenvector_centrality_leader"),
        ("DC_own_rel + T", ["dc_own_rel", "trimesters"] + CONTROLS, "dc_own_rel"),
        ("EV_rel + T", ["ev_rel", "trimesters"] + CONTROLS, "ev_rel"),
        ("DC + T (dc)", ["diffusion_centrality_leader", "trimesters"] + CONTROLS, "diffusion_centrality_leader"),
    ]:
        bs, ps, vs = [], [], []
        for v in d["village"]:
            f = fit_ols(d[d["village"] != v], cols)
            bs.append(f.params[target]); ps.append(f.pvalues[target]); vs.append(v)
        imax_p = int(np.argmax(ps))
        imin_b = int(np.argmin(bs))
        imax_b = int(np.argmax(bs))
        print(f"  {label:18s}: b in [{bs[imin_b]:.3f} (drop v={vs[imin_b]}), {bs[imax_b]:.3f} (drop v={vs[imax_b]})], max p_t = {ps[imax_p]:.4f} (drop v={vs[imax_p]})")

    # 6I. Panel data test: take-up at a COMMON elapsed trimester t in panel.dta!
    print("\n--- 6I. Panel data check: take-up at fixed elapsed trimester t (panel.dta) ---")
    panel = pd.read_stata(STATA_DATA / "panel.dta").astype({"village": int, "numHH": float})
    for t_fixed in [2, 3, 4, 5, 6]:
        pt = panel[panel["t"] == t_fixed].merge(
            d[["village", "months", "trimesters", "dc_own_rel", "ev_rel", f"dc_t{t_fixed}", f"dc_t{t_fixed}_rel", f"cc_t{t_fixed}"]],
            on="village",
            validate="1:1",
        )
        # Note: dynamicMF_empirical in panel.dta - check if non-na
        pt = pt.dropna(subset=["dynamicMF_empirical"])
        f_base = fit_ols(pt, CONTROLS, ycol="dynamicMF_empirical")
        f_cc = fit_ols(pt, [f"cc_t{t_fixed}"] + CONTROLS, ycol="dynamicMF_empirical")
        f_dc = fit_ols(pt, [f"dc_t{t_fixed}"] + CONTROLS, ycol="dynamicMF_empirical")
        f_dcr = fit_ols(pt, [f"dc_t{t_fixed}_rel"] + CONTROLS, ycol="dynamicMF_empirical")
        f_ev = fit_ols(pt, ["eigenvector_centrality_leader"] + CONTROLS, ycol="dynamicMF_empirical")
        f_evr = fit_ols(pt, ["ev_rel"] + CONTROLS, ycol="dynamicMF_empirical")
        print(
            f"  t={t_fixed} (N={len(pt):2d}, mean_y={pt['dynamicMF_empirical'].mean():.3f}): "
            f"base R2={f_base.rsquared:.3f} | "
            f"CC_t{t_fixed} b={f_cc.params[f'cc_t{t_fixed}']:+.3f} (p={f_cc.pvalues[f'cc_t{t_fixed}']:.3f}, R2={f_cc.rsquared:.3f}) | "
            f"DC_t{t_fixed} b={f_dc.params[f'dc_t{t_fixed}']:+.3f} (p={f_dc.pvalues[f'dc_t{t_fixed}']:.3f}, R2={f_dc.rsquared:.3f}) | "
            f"DC_rel b={f_dcr.params[f'dc_t{t_fixed}_rel']:+.3f} (p={f_dcr.pvalues[f'dc_t{t_fixed}_rel']:.3f}, R2={f_dcr.rsquared:.3f}) | "
            f"EV b={f_ev.params['eigenvector_centrality_leader']:+.3f} (p={f_ev.pvalues['eigenvector_centrality_leader']:.3f}, R2={f_ev.rsquared:.3f}) | "
            f"EV_rel b={f_evr.params['ev_rel']:+.3f} (p={f_evr.pvalues['ev_rel']:.3f}, R2={f_evr.rsquared:.3f})"
        )

    # 6J. Control for 1/sqrt(numHH) instead of numHH for eigenvector!
    print("\n--- 6J. Controlling for 1/sqrt(numHH) for Eigenvector centrality ---")
    d["inv_sqrt_numHH"] = 1.0 / np.sqrt(d["numHH"])
    d["inv_sqrt_giant"] = 1.0 / np.sqrt(d["n_giant"])
    alt_ctrls = ["inv_sqrt_numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders"]
    for label, cols, target in [
        ("EV + linear numHH", ["eigenvector_centrality_leader"] + CONTROLS, "eigenvector_centrality_leader"),
        ("EV + 1/sqrt(numHH)", ["eigenvector_centrality_leader"] + alt_ctrls, "eigenvector_centrality_leader"),
        ("EV + T + linear numHH", ["eigenvector_centrality_leader", "trimesters"] + CONTROLS, "eigenvector_centrality_leader"),
        ("EV + T + 1/sqrt(numHH)", ["eigenvector_centrality_leader", "trimesters"] + alt_ctrls, "eigenvector_centrality_leader"),
        ("EV + T + both size terms", ["eigenvector_centrality_leader", "trimesters", "inv_sqrt_numHH"] + CONTROLS, "eigenvector_centrality_leader"),
    ]:
        ft = fit_ols(d, cols)
        print(f"  {label:28s}: b={ft.params[target]:+.3f} (SE={ft.bse[target]:.3f}, pt={ft.pvalues[target]:.3f}) R2={ft.rsquared:.3f} AdjR2={ft.rsquared_adj:.3f}")


if __name__ == "__main__":
    d = build_independent_dataset()
    check_5_all_note_numbers(d)
    check_6_reasoning_stress_tests(d)
