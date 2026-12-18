"""Independent audit for Check 1 (Alignment) and Check 2 (Table 3 reproduction)."""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "datav4.0"
STATA_DATA = RAW / "Stata Replication" / "data"
MATLAB_GMM = RAW / "Matlab Replication" / "GMMDiffusion"
NETS = RAW / "Matlab Replication" / "India Networks"


def parse_matlab_vills_and_tmonths(mfile: Path):
    text = mfile.read_text()
    vills_match = re.search(r"vills\s*=\s*\[([^\]]+)\]", text)
    tmonths_match = re.search(r"TMonths\s*=\s*\[([^\]]+)\]", text)
    assert vills_match and tmonths_match

    # Expand Matlab range notation like 1:4
    vills = []
    for tok in re.split(r"[,\s]+", vills_match.group(1).strip()):
        if not tok:
            continue
        if ":" in tok:
            a, b = map(int, tok.split(":"))
            vills.extend(range(a, b + 1))
        else:
            vills.append(int(tok))

    tmonths = [int(x) for x in re.split(r"[,\s]+", tmonths_match.group(1).strip()) if x]
    return vills, tmonths


def check_alignment():
    print("=" * 72)
    print("CHECK 1: ALIGNMENT (VILLAGES, TMONTHS, ADJACENCY, PANEL.DTA)")
    print("=" * 72)

    m_vills, m_months = parse_matlab_vills_and_tmonths(MATLAB_GMM / "Main_models_1_3.m")
    m2_vills, m2_months = parse_matlab_vills_and_tmonths(MATLAB_GMM / "Main_models_2_4.m")
    m3_vills, m3_months = parse_matlab_vills_and_tmonths(MATLAB_GMM / "simulaton_model3.m")
    assert m_vills == m2_vills == m3_vills
    assert m_months == m2_months == m3_months

    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import common

    print(f"Matlab vills len={len(m_vills)}, common.VILLAGES len={len(common.VILLAGES)}")
    print(f"Exact VILLAGES match: {m_vills == common.VILLAGES}")
    print(f"Exact MONTHS match:   {m_months == common.MONTHS}")
    if m_vills != common.VILLAGES:
        print("DIFF VILLAGES:", [(i, a, b) for i, (a, b) in enumerate(zip(m_vills, common.VILLAGES)) if a != b])
    if m_months != common.MONTHS:
        print("DIFF MONTHS:", [(i, a, b) for i, (a, b) in enumerate(zip(m_months, common.MONTHS)) if a != b])

    t_trimesters = [int(np.ceil(m / 4)) + 1 for m in m_months]
    t_no_plus1 = [int(np.ceil(m / 4)) for m in m_months]
    print(f"T = ceil(TMonths/4)+1: min={min(t_trimesters)}, max={max(t_trimesters)}, mean={np.mean(t_trimesters):.4f}")
    print(f"ceil(TMonths/4):       min={min(t_no_plus1)}, max={max(t_no_plus1)}, mean={np.mean(t_no_plus1):.4f}")
    print(f"TMonths/4:             min={min(m_months)/4:.2f}, max={max(m_months)/4:.2f}, mean={np.mean(m_months)/4:.4f}")

    # Check cross_sectional.dta village list & order
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta")
    cs_vills = cs["village"].astype(int).tolist()
    print(f"cross_sectional.dta village list matches m_vills exactly (including order): {cs_vills == m_vills}")
    print(f"cross_sectional.dta village set matches m_vills set: {set(cs_vills) == set(m_vills)}")

    # Check panel.dta max t vs TMonths / T!
    panel = pd.read_stata(STATA_DATA / "panel.dta")
    print("\npanel.dta columns:", list(panel.columns))
    print("panel.dta shape:", panel.shape)
    if "village" in panel.columns and "t" in panel.columns:
        panel_t = panel.groupby("village")["t"].agg(["min", "max", "count"]).reset_index()
        panel_t["village"] = panel_t["village"].astype(int)
        df_m = pd.DataFrame({
            "village": m_vills,
            "TMonths": m_months,
            "T_matlab": t_trimesters,
            "ceil_m4": t_no_plus1,
        })
        mrg = df_m.merge(panel_t, on="village", how="outer")
        mrg["diff_max_vs_T"] = mrg["max"] - mrg["T_matlab"]
        mrg["diff_max_vs_ceil"] = mrg["max"] - mrg["ceil_m4"]
        print("\npanel.dta t.max vs T_matlab (= ceil(TMonths/4)+1) and ceil(TMonths/4):")
        print(mrg[["village", "TMonths", "ceil_m4", "T_matlab", "min", "max", "count", "diff_max_vs_T", "diff_max_vs_ceil"]].to_string(index=False))

    # Check adjacencymatrix.mat alignment with village CSVs and cross_sectional.dta
    X = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    print(f"\nadjacencymatrix.mat X shape: {X.shape}")
    cs_idx = cs.set_index(cs["village"].astype(int))
    max_deg_diff = 0.0
    max_eig_diff = 0.0
    asym_count = 0
    diag_nonzero = 0
    nonbinary = 0
    size_mismatches = []
    for k, v in enumerate(m_vills):
        A = np.asarray(X[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders_all = np.loadtxt(NETS / f"HHhasALeader{v}.csv")
        leaders = leaders_all[:, 1].astype(bool)[giant]
        mf_all = np.loadtxt(NETS / f"MF{v}.csv")
        if A.shape != (giant.sum(), giant.sum()):
            size_mismatches.append((v, A.shape, int(giant.sum())))
        if not np.allclose(A, A.T):
            asym_count += 1
        if np.any(np.diag(A) != 0):
            diag_nonzero += 1
        if not np.all(np.isin(A, [0.0, 1.0])):
            nonbinary += 1
        deg_l = A.sum(axis=1)[leaders].mean()
        max_deg_diff = max(max_deg_diff, abs(deg_l - cs_idx.loc[v, "degree_leader"]))
        evals, evecs = np.linalg.eigh(A)
        ev = np.abs(evecs[:, -1])
        ev_l = ev[leaders].mean()
        max_eig_diff = max(max_eig_diff, abs(ev_l - cs_idx.loc[v, "eigenvector_centrality_leader"]))

        # Also check mf (non-leader takeup) in cross_sectional.dta vs MF{v}.csv (all HH vs giant)
        mf_nonleader_all = mf_all[~leaders_all[:, 1].astype(bool)].mean()
        mf_nonleader_giant = mf_all[giant][~leaders].mean()
        cs_mf = cs_idx.loc[v, "mf"]
        if k < 3:
            print(f"  v={v}: cs_mf={cs_mf:.6f}, mf_all={mf_nonleader_all:.6f}, mf_giant={mf_nonleader_giant:.6f}, deg_diff={abs(deg_l - cs_idx.loc[v, 'degree_leader']):.2e}")

    print(f"Size mismatches: {size_mismatches}")
    print(f"Asymmetric matrices: {asym_count}, nonzero diag: {diag_nonzero}, nonbinary: {nonbinary}")
    print(f"Max |recomputed degree_leader - cs degree_leader|: {max_deg_diff:.6e}")
    print(f"Max |recomputed eig_leader    - cs eig_leader|:    {max_eig_diff:.6e}")

    # Check mf across all 43 villages: all HH vs giant
    diffs_all = []
    diffs_giant = []
    for k, v in enumerate(m_vills):
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders_all = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)
        mf_all = np.loadtxt(NETS / f"MF{v}.csv")
        cs_mf = cs_idx.loc[v, "mf"]
        diffs_all.append(abs(cs_mf - mf_all[~leaders_all].mean()))
        diffs_giant.append(abs(cs_mf - mf_all[giant][~leaders_all[giant]].mean()))
    print(f"Max |cs.mf - MF_all(~leaders)|:   {max(diffs_all):.6e}")
    print(f"Max |cs.mf - MF_giant(~leaders)|: {max(diffs_giant):.6e}")


def check_table3():
    print("\n" + "=" * 72)
    print("CHECK 2: STATA ABBREVIATIONS, HC1 vs STATA ROBUST, TABLE 3 COLS 1-4")
    print("=" * 72)

    reader = pd.io.stata.StataReader(STATA_DATA / "cross_sectional.dta")
    var_labels = reader.variable_labels()
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta")
    print("All columns in cross_sectional.dta:")
    for col in cs.columns:
        print(f"  {col:35s} dtype={str(cs[col].dtype):10s} n_na={cs[col].isna().sum():2d} label={var_labels.get(col, '')!r}")

    abbrevs = ["numHH", "sav", "shg", "fracGM", "fractionLeader"]
    print("\nStata abbreviation resolution (prefix matching):")
    for ab in abbrevs:
        matches = [c for c in cs.columns if c.startswith(ab)]
        print(f"  {ab:15s} -> {matches}")

    # Check numHH dtype (int/float) and check whether float cast changes anything
    print("\nnumHH dtype in dta:", cs["numHH"].dtype, "min/max:", cs["numHH"].min(), cs["numHH"].max())

    # Check statsmodels HC1 vs use_t
    controls = ["numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders"]
    other_cents = [
        "degree_leader",
        "eigenvector_centrality_leader",
        "between_centrality_leader",
        "bonacich_centrality_leader",
        "decay_centrality_leader",
        "closeness_centrality_leader",
    ]
    specs = [
        ("Col 1 (Comm)", ["communication_centrality_leader"] + controls),
        ("Col 2 (Diff)", ["diffusion_centrality_leader"] + controls),
        ("Col 3 (Comm + 6 std)", ["communication_centrality_leader"] + other_cents + controls),
        ("Col 4 (Diff + 6 std)", ["diffusion_centrality_leader"] + other_cents + controls),
    ]

    # Paper Table 3 published values (Science 2013, p. 1236498-5)
    paper_t3 = {
        "Col 1 (Comm)": {
            "communication_centrality_leader": (0.766, 0.335),
            "R2": 0.406,
        },
        "Col 2 (Diff)": {
            "diffusion_centrality_leader": (0.022, 0.007),
            "R2": 0.442,
        },
        "Col 3 (Comm + 6 std)": {
            "communication_centrality_leader": (0.713, 0.428),
            "degree_leader": (-0.005, 0.006),
            "eigenvector_centrality_leader": (3.572, 2.330),
            "between_centrality_leader": (1.709, 1.776),
            "bonacich_centrality_leader": (-0.072, 0.070),
            "decay_centrality_leader": (0.032, 0.047),
            "closeness_centrality_leader": (-1.077, 1.551),
            "R2": 0.530,
        },
        "Col 4 (Diff + 6 std)": {
            "diffusion_centrality_leader": (0.018, 0.009),
            "degree_leader": (-0.003, 0.006),
            "eigenvector_centrality_leader": (3.692, 2.265),
            "between_centrality_leader": (1.710, 1.687),
            "bonacich_centrality_leader": (-0.106, 0.063),
            "decay_centrality_leader": (0.034, 0.045),
            "closeness_centrality_leader": (-0.891, 1.496),
            "R2": 0.515,
        },
    }

    cs_f = cs.astype({"numHH": float})
    for name, cols in specs:
        X = sm.add_constant(cs_f[cols])
        y = cs_f["mf"]
        fit_hc1 = sm.OLS(y, X).fit(cov_type="HC1")
        fit_hc1_t = sm.OLS(y, X).fit(cov_type="HC1", use_t=True)
        print(f"\n--- {name} (N={int(fit_hc1.nobs)}, k={X.shape[1]}, df_resid={int(fit_hc1.df_resid)}, default use_t={fit_hc1.use_t}) ---")
        pub = paper_t3[name]
        print(f"  R^2: ours={fit_hc1.rsquared:.4f} (3dp: {fit_hc1.rsquared:.3f}) vs paper={pub['R2']:.3f}")
        for var, val in pub.items():
            if var == "R2":
                continue
            pb, pse = val
            b = fit_hc1.params[var]
            se = fit_hc1.bse[var]
            pz = fit_hc1.pvalues[var]
            pt = fit_hc1_t.pvalues[var]
            match_b = round(b, 3) == pb
            match_se = round(se, 3) == pse
            print(f"  {var:33s}: ours={b:7.3f} ({se:.3f}) vs paper={pb:7.3f} ({pse:.3f})  match=({match_b},{match_se})  p_z={pz:.4f} p_t={pt:.4f}")

    # Also check HC0, HC1, HC2, HC3 on Col 1 to verify HC1 is exact Stata robust
    X1 = sm.add_constant(cs_f[["communication_centrality_leader"] + controls])
    print("\nCov type comparison on Col 1 SE for communication_centrality_leader (paper=0.335):")
    for ct in ["nonrobust", "HC0", "HC1", "HC2", "HC3"]:
        f = sm.OLS(cs_f["mf"], X1).fit(cov_type=ct)
        print(f"  {ct:10s}: SE={f.bse['communication_centrality_leader']:.6f} (3dp={f.bse['communication_centrality_leader']:.3f}), use_t={f.use_t}")


if __name__ == "__main__":
    check_alignment()
    check_table3()
