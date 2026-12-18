"""Independent audit for Check 4: Communication centrality port vs Matlab & authors' series."""

from pathlib import Path
import numpy as np
import pandas as pd
import scipy.io as sio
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


def load_all_villages():
    X = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    vdata = []
    for k, (v, m) in enumerate(zip(VILLS, TMONTHS)):
        A = np.asarray(X[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders_all = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)
        mf_all = np.loadtxt(NETS / f"MF{v}.csv").astype(bool)
        cov_all = np.loadtxt(NETS / f"hhcovariates{v}.csv")[:, :6]
        vdata.append({
            "v": v, "m": m, "T": int(np.ceil(m / 4)) + 1,
            "A": A, "giant": giant,
            "leaders": leaders_all[giant],
            "mf": mf_all[giant],
            "Z": cov_all[giant],
            "leaders_all": leaders_all,
            "mf_all": mf_all,
            "Z_all": cov_all,
        })
    return vdata


def simulate_variants(A, p_takeup, leaders, seed_node, periods, qN, qP, n_sim, rng):
    """Exact port of diffusion_model.m tracking multiple denominator/inclusion variants."""
    n = A.shape[0]
    contagious = np.zeros((n_sim, n), dtype=bool)
    contagious[:, seed_node] = True
    contagious_before = np.zeros_like(contagious)
    infected = np.zeros_like(contagious)

    non_seed = np.ones(n, dtype=bool)
    non_seed[seed_node] = False
    non_leaders = ~leaders

    # Variants tracked at each period t=1..periods:
    # 1. all_N: sum(infected) / N  (what scripts/communication.py does)
    # 2. excl_seed_Nm1: mean(infected[:, non_seed])  (exclude seed from num & denom)
    # 3. excl_seed_N: sum(infected[:, non_seed]) / N  (exclude seed from num only)
    # 4. non_leaders: mean(infected[:, non_leaders])  (like simulaton_model3.m line 168)
    res = {k: np.empty(periods) for k in ["all_N", "excl_seed_Nm1", "excl_seed_N", "non_leaders"]}

    for t in range(periods):
        newly = contagious & ~contagious_before
        infected |= newly & (rng.random((n_sim, n)) < p_takeup)
        contagious_before |= contagious

        # Record BEFORE transmission (matches diffusion_model.m line 36: sum(infectedbefore)/N)
        res["all_N"][t] = infected.mean()
        res["excl_seed_Nm1"][t] = infected[:, non_seed].mean()
        res["excl_seed_N"][t] = infected[:, non_seed].sum(axis=1).mean() / n
        res["non_leaders"][t] = infected[:, non_leaders].mean()

        q = np.where(infected, qP, qN) * contagious
        log_miss = np.log1p(-q) @ A
        contagious = contagious_before | (rng.random((n_sim, n)) < -np.expm1(log_miss))

    return res


def main():
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta").set_index("village")
    repo_comm = pd.read_csv(DERIVED / "communication.csv").set_index("village")
    vdata = load_all_villages()

    # Check logit on giant-component leaders vs all leaders
    Z_l_giant = np.vstack([d["Z"][d["leaders"]] for d in vdata])
    y_l_giant = np.concatenate([d["mf"][d["leaders"]] for d in vdata]).astype(float)
    Z_l_all = np.vstack([d["Z_all"][d["leaders_all"]] for d in vdata])
    y_l_all = np.concatenate([d["mf_all"][d["leaders_all"]] for d in vdata]).astype(float)

    fit_giant = sm.Logit(y_l_giant, sm.add_constant(Z_l_giant)).fit(disp=0)
    fit_all = sm.Logit(y_l_all, sm.add_constant(Z_l_all)).fit(disp=0)
    print(f"Leaders in giant component: {len(y_l_giant)} (taking: {int(y_l_giant.sum())}, rate: {y_l_giant.mean():.4f})")
    print(f"Leaders in all HH:          {len(y_l_all)} (taking: {int(y_l_all.sum())}, rate: {y_l_all.mean():.4f})")
    print("Logit betas (giant):", np.round(fit_giant.params, 6))
    print("Logit betas (all):  ", np.round(fit_all.params, 6))

    # First check repo's existing data/derived/communication.csv against authors' series!
    auth = cs.loc[VILLS, "communication_centrality_leader"].astype(float)
    repo_own = repo_comm.loc[VILLS, "cc_own_t"].astype(float)
    diff_repo = repo_own - auth
    print("\n--- Repo data/derived/communication.csv vs authors' communication_centrality_leader ---")
    print(f"  corr: {repo_own.corr(auth):.6f}")
    print(f"  mean repo={repo_own.mean():.6f}, mean auth={auth.mean():.6f}, mean(repo-auth)={diff_repo.mean():+.6f}")
    print(f"  max |repo - auth| = {diff_repo.abs().max():.6f} (village {diff_repo.abs().idxmax()})")
    print(f"  min (repo - auth) = {diff_repo.min():+.6f} (village {diff_repo.idxmin()})")
    print(f"  max (repo - auth) = {diff_repo.max():+.6f} (village {diff_repo.idxmax()})")
    print(f"  count(repo > auth) = {(diff_repo > 0).sum()} / 43")
    print(f"  authors 10th/90th pct: {np.percentile(auth, 10):.5f} / {np.percentile(auth, 90):.5f}, min={auth.min():.5f}, max={auth.max():.5f}")

    # Run independent simulation with 2000 sims per leader and different seed
    rng = np.random.default_rng(987654321)
    betas = fit_giant.params
    rows = []
    for d in vdata:
        v, m, T, A, leaders, Z = d["v"], d["m"], d["T"], d["A"], d["leaders"], d["Z"]
        p_takeup = 1.0 / (1.0 + np.exp(-(betas[0] + Z @ betas[1:])))
        periods = max(T, 10)
        acc = {k: np.zeros(periods) for k in ["all_N", "excl_seed_Nm1", "excl_seed_N", "non_leaders"]}
        lead_idx = np.flatnonzero(leaders)
        for node in lead_idx:
            r = simulate_variants(A, p_takeup, leaders, node, periods, 0.05, 0.35, 1000, rng)
            for k in acc:
                acc[k] += r[k]
        for k in acc:
            acc[k] /= len(lead_idx)

        row = {
            "v": v, "m": m, "T": T, "N": A.shape[0], "N_all": len(d["giant"]),
            "L": len(lead_idx),
            "auth": float(cs.loc[v, "communication_centrality_leader"]),
            "repo_own": float(repo_comm.loc[v, "cc_own_t"]),
            "all_N_own": acc["all_N"][T - 1],
            "excl_seed_Nm1_own": acc["excl_seed_Nm1"][T - 1],
            "excl_seed_N_own": acc["excl_seed_N"][T - 1],
            "non_leaders_own": acc["non_leaders"][T - 1],
            "all_N_t4": acc["all_N"][3],
            "all_N_t6": acc["all_N"][5],
            "all_N_t8": acc["all_N"][7],
            "excl_seed_Nm1_t6": acc["excl_seed_Nm1"][5],
            "non_leaders_t6": acc["non_leaders"][5],
            "mean_p_seed_over_N": p_takeup[lead_idx].mean() / A.shape[0],
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    print("\n--- Independent simulation (1000 sims, fresh seed) vs authors' series ---")
    for col in ["all_N_own", "excl_seed_Nm1_own", "excl_seed_N_own", "non_leaders_own"]:
        gap = df[col] - df["auth"]
        print(
            f"  {col:18s}: r={df[col].corr(df['auth']):.6f}, "
            f"mean={df[col].mean():.6f} (auth={df['auth'].mean():.6f}), "
            f"mean_diff={gap.mean():+.6f}, RMSE={np.sqrt((gap**2).mean()):.6f}, "
            f"max|gap|={gap.abs().max():.6f}, n_pos={(gap>0).sum()}/43"
        )

    print("\nInspect villages with smallest T and largest |all_N_own - auth|:")
    df["diff_all_N"] = df["all_N_own"] - df["auth"]
    df["diff_excl_seed"] = df["excl_seed_Nm1_own"] - df["auth"]
    df["diff_non_lead"] = df["non_leaders_own"] - df["auth"]
    print(df.sort_values("T").head(12)[
        ["v", "m", "T", "N", "auth", "all_N_own", "excl_seed_Nm1_own", "non_leaders_own", "diff_all_N", "diff_excl_seed", "diff_non_lead", "mean_p_seed_over_N"]
    ].to_string(index=False))

    print("\nTop 10 largest |all_N_own - auth|:")
    print(df.reindex(df["diff_all_N"].abs().sort_values(ascending=False).index).head(10)[
        ["v", "m", "T", "N", "auth", "all_N_own", "excl_seed_Nm1_own", "non_leaders_own", "diff_all_N", "diff_excl_seed", "diff_non_lead"]
    ].to_string(index=False))

    # Also check: what does OLS at common T=6 look like for our independent run and for excl_seed / non_leaders?
    controls = ["numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders"]
    cs_f = cs.reset_index().astype({"village": int, "numHH": float})
    mrg = cs_f.merge(df, left_on="village", right_on="v")
    print("\n--- Regression at common T=6 with fresh seed & variants (HC1, t-test & z-test) ---")
    for col in ["all_N_t4", "all_N_t6", "all_N_t8", "excl_seed_Nm1_t6", "non_leaders_t6"]:
        X = sm.add_constant(mrg[[col] + controls])
        fit_z = sm.OLS(mrg["mf"], X).fit(cov_type="HC1")
        fit_t = sm.OLS(mrg["mf"], X).fit(cov_type="HC1", use_t=True)
        print(f"  {col:18s}: b={fit_z.params[col]:+.3f} (SE={fit_z.bse[col]:.3f}), R2={fit_z.rsquared:.3f}, p_z={fit_z.pvalues[col]:.3f}, p_t={fit_t.pvalues[col]:.3f}")

    # Check correlation between fresh seed all_N_t6 and repo cc_t6
    repo_t6 = repo_comm.loc[VILLS, "cc_t6"].to_numpy()
    print(f"\n  corr(fresh all_N_t6, repo cc_t6) = {np.corrcoef(df['all_N_t6'], repo_t6)[0, 1]:.6f}")
    df.to_csv(ROOT / "audit_work" / "comm_audit.csv", index=False)


if __name__ == "__main__":
    main()
