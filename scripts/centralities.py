"""Recompute leaders' diffusion and eigenvector centrality, village by village.

Diffusion centrality (paper, Eq. 5) is DC(g, q, T) = sum_{t=1..T} (q g)^t 1 with
q = 1 / largest eigenvalue of g. The authors set T to each village's own number
of trimesters of exposure. We first reproduce their series with that T, then
recompute it with one T for every village.
"""

import numpy as np
import pandas as pd
from common import (
    COMMON_T,
    DERIVED,
    MONTHS,
    TABS,
    VILLAGES,
    load_cross_section,
    load_village,
    trimesters,
)

SWEEP = range(1, 12)


def diffusion_centrality(adjacency, q, horizons):
    """Return {T: DC vector} for every T in horizons, sharing the matrix powers."""
    step = q * adjacency
    power = np.eye(len(adjacency))
    total = np.zeros(len(adjacency))
    out = {}
    for t in range(1, max(horizons) + 1):
        power = power @ step
        total = total + power.sum(axis=1)
        if t in horizons:
            out[t] = total.copy()
    return out


def main():
    rows = []
    for k, village in enumerate(VILLAGES):
        adjacency, leader, _, _ = load_village(k)
        eigenvalues, eigenvectors = np.linalg.eigh(adjacency)
        eigenvector = np.abs(eigenvectors[:, -1])
        t_own = trimesters(MONTHS[k])
        dc = diffusion_centrality(
            adjacency, 1 / eigenvalues[-1], set(SWEEP) | {t_own, COMMON_T}
        )
        row = {
            "village": village,
            "months": MONTHS[k],
            "trimesters": t_own,
            "households": len(adjacency),
            "leaders": int(leader.sum()),
            "dc_own_t": dc[t_own][leader].mean(),
            "dc_own_relative": dc[t_own][leader].mean() / dc[t_own].mean(),
            "eigenvector": eigenvector[leader].mean(),
            "eigenvector_relative": eigenvector[leader].mean() / eigenvector.mean(),
            "dc_common": dc[COMMON_T][leader].mean(),
            "dc_common_relative": dc[COMMON_T][leader].mean() / dc[COMMON_T].mean(),
        }
        row.update({f"dc_t{t}": dc[t][leader].mean() for t in SWEEP})
        row.update({f"dc_rel_t{t}": dc[t][leader].mean() / dc[t].mean() for t in SWEEP})
        rows.append(row)

    ours = pd.DataFrame(rows)
    DERIVED.mkdir(parents=True, exist_ok=True)
    ours.to_csv(DERIVED / "centralities.csv", index=False)

    theirs = load_cross_section()
    both = ours.merge(theirs, on="village", validate="1:1")
    lines = [
        "# Recomputed centralities against the authors' cross_sectional.dta",
        "",
        "| Measure | Correlation | Largest absolute gap | Authors' mean |",
        "|---|---|---|---|",
    ]
    for mine, authors in [
        ("dc_own_t", "diffusion_centrality_leader"),
        ("eigenvector", "eigenvector_centrality_leader"),
    ]:
        r = np.corrcoef(both[mine], both[authors])[0, 1]
        gap = (both[mine] - both[authors]).abs().max()
        lines.append(
            f"| {authors} | {r:.5f} | {gap:.5f} | {both[authors].mean():.4f} |"
        )
    lines += [
        "",
        "Diffusion centrality uses each village's own T = ceil(months/4) + 1.",
    ]
    (TABS / "centrality_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
