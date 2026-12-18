"""Independent audit for Check 3: Diffusion centrality and eigenvector centrality."""

from pathlib import Path
import numpy as np
import pandas as pd
import scipy.io as sio

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "datav4.0"
STATA_DATA = RAW / "Stata Replication" / "data"
NETS = RAW / "Matlab Replication" / "India Networks"

VILLS = [1, 2, 3, 4, 6, 9, 12, 15, 19, 20, 21, 23, 24, 25, 29, 31, 32, 33, 36,
         39, 42, 43, 45, 46, 47, 48, 50, 51, 52, 55, 57, 59, 60, 62, 64, 65,
         67, 68, 70, 71, 72, 73, 75]
TMONTHS = [31, 35, 15, 35, 13, 2, 32, 5, 31, 35, 31, 29, 19, 22, 25, 25, 23, 23,
           24, 25, 26, 24, 17, 16, 17, 13, 19, 20, 20, 19, 22, 14, 12, 15, 10,
           19, 18, 18, 19, 19, 19, 17, 17]


def dc_vec(A: np.ndarray, q: float, T: int) -> np.ndarray:
    n = A.shape[0]
    ones = np.ones(n, dtype=float)
    # Direct matrix-vector iteration: v_t = (q A)^t 1 = q A v_{t-1}
    v = ones.copy()
    total = np.zeros(n, dtype=float)
    for _ in range(T):
        v = q * (A @ v)
        total += v
    return total


def main():
    cs = pd.read_stata(STATA_DATA / "cross_sectional.dta").set_index("village")
    X = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]

    rows = []
    for k, (v, m) in enumerate(zip(VILLS, TMONTHS)):
        A = np.asarray(X[k, 0], dtype=float)
        giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
        leaders_all = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)
        leaders = leaders_all[giant]

        evals, evecs = np.linalg.eigh(A)
        lam1 = evals[-1]
        q = 1.0 / lam1
        T = int(np.ceil(m / 4)) + 1

        dc = dc_vec(A, q, T)
        dc_l = dc[leaders].mean()

        # Also check T-1 and T+1
        dc_Tm1 = dc_vec(A, q, T - 1)[leaders].mean()
        dc_Tp1 = dc_vec(A, q, T + 1)[leaders].mean()

        # Check eigenvector centrality
        ev = np.abs(evecs[:, -1])
        ev_l = ev[leaders].mean()

        # Check degree
        deg_l = A.sum(axis=1)[leaders].mean()

        a_dc = float(cs.loc[v, "diffusion_centrality_leader"])
        a_ev = float(cs.loc[v, "eigenvector_centrality_leader"])
        a_deg = float(cs.loc[v, "degree_leader"])

        # Check what if leaders NOT in giant component were counted as 0 in denominator?
        n_leaders_all = int(leaders_all.sum())
        n_leaders_giant = int(leaders.sum())

        rows.append({
            "v": v, "m": m, "T": T, "N_giant": A.shape[0], "N_all": len(giant),
            "L_giant": n_leaders_giant, "L_all": n_leaders_all,
            "lam1": lam1, "dc_mine": dc_l, "dc_auth": a_dc, "dc_diff": dc_l - a_dc,
            "dc_Tm1": dc_Tm1, "dc_Tp1": dc_Tp1,
            "ev_mine": ev_l, "ev_auth": a_ev, "ev_diff": ev_l - a_ev,
            "deg_diff": deg_l - a_deg,
        })

    df = pd.DataFrame(rows)
    print("DC comparison (sorted by |dc_diff| desc, top 15):")
    print(df.reindex(df["dc_diff"].abs().sort_values(ascending=False).index).head(15)[
        ["v", "m", "T", "N_giant", "N_all", "L_giant", "L_all", "lam1", "dc_mine", "dc_auth", "dc_diff", "ev_diff", "deg_diff"]
    ].to_string(index=False))

    print("\nSummary:")
    print(f"  DC corr:      {df['dc_mine'].corr(df['dc_auth']):.10f}")
    print(f"  DC max |gap|: {df['dc_diff'].abs().max():.10f}")
    print(f"  DC mean diff: {df['dc_diff'].mean():.10f}")
    print(f"  EV corr:      {df['ev_mine'].corr(df['ev_auth']):.10f}")
    print(f"  EV max |gap|: {df['ev_diff'].abs().max():.10f}")
    print(f"  DEG max |gap|:{df['deg_diff'].abs().max():.10f}")
    print(f"  Villages with L_all != L_giant: {(df['L_all'] != df['L_giant']).sum()}")
    print("  dtypes in cross_sectional.dta:")
    for c in ["diffusion_centrality_leader", "eigenvector_centrality_leader", "communication_centrality_leader", "degree_leader"]:
        print(f"    {c}: {cs[c].dtype}")

    # Test if rounding q (e.g. 4 decimal places) explains dc_diff
    for decimals in [3, 4, 5, 6]:
        diffs = []
        for k, (v, m) in enumerate(zip(VILLS, TMONTHS)):
            A = np.asarray(X[k, 0], dtype=float)
            giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
            leaders = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
            lam1 = np.linalg.eigvalsh(A)[-1]
            T = int(np.ceil(m / 4)) + 1
            q_r = round(1.0 / lam1, decimals)
            diffs.append(abs(dc_vec(A, q_r, T)[leaders].mean() - float(cs.loc[v, "diffusion_centrality_leader"])))
        print(f"  If q rounded to {decimals} dp: max |gap| = {max(diffs):.6f}")

    # Check if DC in authors' data used T = ceil(m/4) vs T = ceil(m/4)+1
    print(f"  If T = ceil(m/4) (no +1):   corr={df['dc_Tm1'].corr(df['dc_auth']):.6f}, max|gap|={(df['dc_Tm1']-df['dc_auth']).abs().max():.6f}")
    print(f"  If T = ceil(m/4)+2:         corr={df['dc_Tp1'].corr(df['dc_auth']):.6f}, max|gap|={(df['dc_Tp1']-df['dc_auth']).abs().max():.6f}")

    # Check whether DC difference correlates with q or T or whether Stata float32 explains it
    # Wait: check float32 representation of dc_mine
    f32_diff = np.abs(df["dc_mine"].astype(np.float32).astype(float) - df["dc_auth"])
    print(f"  Max |float32(dc_mine) - dc_auth|: {f32_diff.max():.10f}")
    # Check if authors computed q = 1/lam1 with float32 or eigs tolerance
    print("\nInspect ratio dc_auth / dc_mine for top 10 diff villages:")
    sub = df.reindex(df["dc_diff"].abs().sort_values(ascending=False).index).head(10).copy()
    sub["rel_diff"] = sub["dc_diff"] / sub["dc_auth"]
    print(sub[["v", "T", "lam1", "dc_mine", "dc_auth", "dc_diff", "rel_diff"]].to_string(index=False))


if __name__ == "__main__":
    main()
