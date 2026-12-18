"""Simulate leaders' communication centrality from the paper's model.

Communication centrality of a household is the fraction of the other households
that participate when that household alone is first informed, simulating the
information model with the paper's estimates (qN = 0.05, qP = 0.35) for T
periods. The authors ship the series but not the code that produced it, so
this is a port of their GMMDiffusion/diffusion_model.m with a single seed:

1. Newly informed households take up with a logit probability in their own
   covariates (coefficients from a logit of leaders' take-up, as glmfit there).
2. Every household informed so far tells each neighbor, with probability qP if
   it participates and qN if not. Informed households keep transmitting in
   every later period, as in the Matlab.

The seed's own take-up is left out of the share. Counting it inflates the
score by about p_seed / N, which is invisible in the correlation with the
authors' series but shows as a systematic upward gap at short horizons: in
village 9 (T = 2) the share with the seed is 0.0029 against the authors'
0.0019; without it, 0.0019.

Each run records the share after every period, giving the score at each
village's own T (to check the port against the authors' series) and at common
horizons of 2 to 10 periods. A common horizon reuses the same draws as the
own-T score, so the two differ only in where the path is read. The whole
simulation is run under two random seeds to show Monte Carlo noise.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from common import (
    DERIVED,
    HORIZONS,
    MONTHS,
    Q_NONPARTICIPANT,
    Q_PARTICIPANT,
    TABS,
    VILLAGES,
    load_cross_section,
    load_village,
    trimesters,
)

SIMULATIONS = 1000
SEEDS = {"": 20130726, "_s2": 20130727}


def logit_coefficients(villages):
    covariates = np.vstack([z[leader] for _, leader, _, z in villages])
    takeup = np.concatenate([y[leader] for _, leader, y, _ in villages])
    fit = sm.Logit(takeup.astype(float), sm.add_constant(covariates)).fit(disp=0)
    return fit.params


def participation_path(adjacency, p_takeup, seed_node, periods, rng):
    """Mean share of non-seed households participating after each period."""
    n = len(adjacency)
    informed = np.zeros((SIMULATIONS, n), dtype=bool)
    informed[:, seed_node] = True
    informed_before = np.zeros_like(informed)
    participant = np.zeros_like(informed)
    path = np.empty(periods)
    for t in range(periods):
        newly = informed & ~informed_before
        participant |= newly & (rng.random(informed.shape) < p_takeup)
        informed_before |= informed
        q = np.where(participant, Q_PARTICIPANT, Q_NONPARTICIPANT) * informed
        # A household stays uninformed only if every informed neighbor fails.
        log_miss = np.log1p(-q) @ adjacency
        informed = informed_before | (rng.random(informed.shape) < -np.expm1(log_miss))
        path[t] = (participant.sum(axis=1) - participant[:, seed_node]).mean()
    return path / (n - 1)


def simulate(villages, betas, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for k, (adjacency, leader, _, covariates) in enumerate(villages):
        p_takeup = 1 / (1 + np.exp(-(betas[0] + covariates @ betas[1:])))
        t_own = trimesters(MONTHS[k])
        periods = max(t_own, max(HORIZONS))
        paths = np.array(
            [
                participation_path(adjacency, p_takeup, node, periods, rng)
                for node in np.flatnonzero(leader)
            ]
        ).mean(axis=0)
        row = {"village": VILLAGES[k], "cc_own_t": paths[t_own - 1]}
        row.update({f"cc_t{t}": paths[t - 1] for t in HORIZONS})
        rows.append(row)
        print(seed, VILLAGES[k], round(row["cc_own_t"], 4), flush=True)
    return pd.DataFrame(rows).set_index("village")


def main():
    villages = [load_village(k) for k in range(len(VILLAGES))]
    betas = logit_coefficients(villages)
    print("logit coefficients:", np.round(betas, 3))
    runs = [
        simulate(villages, betas, seed).add_suffix(suffix)
        for suffix, seed in SEEDS.items()
    ]
    ours = pd.concat(runs, axis=1).reset_index()
    ours.to_csv(DERIVED / "communication.csv", index=False)

    both = ours.merge(load_cross_section(), on="village", validate="1:1")
    authors = both["communication_centrality_leader"]
    lines = [
        "# Simulated communication centrality against the authors' series",
        "",
        f"{SIMULATIONS} simulations per leader, qN = {Q_NONPARTICIPANT}, "
        f"qP = {Q_PARTICIPANT}, each village's own T, seed household excluded.",
        "",
        "| Run | Correlation | Mean gap (ours - authors) | Largest gap | "
        "Villages above authors |",
        "|---|---|---|---|---|",
    ]
    for suffix, seed in SEEDS.items():
        gap = both[f"cc_own_t{suffix}"] - authors
        lines.append(
            f"| seed {seed} | {both[f'cc_own_t{suffix}'].corr(authors):.4f} | "
            f"{gap.mean():+.5f} | {gap.abs().max():.5f} | {(gap > 0).sum()}/43 |"
        )
    lines += [
        "",
        f"Authors' mean {authors.mean():.4f}, SD {authors.std():.4f}. Correlation of "
        f"the two runs at T = 6: {both['cc_t6'].corr(both['cc_t6_s2']):.4f}.",
    ]
    (TABS / "communication_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
