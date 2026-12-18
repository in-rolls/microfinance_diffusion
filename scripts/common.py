"""Paths, village list and loaders shared by the analysis scripts."""

from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "datav4.0"
NETS = RAW / "Matlab Replication" / "India Networks"
STATA = RAW / "Stata Replication" / "data"
DERIVED = ROOT / "data" / "derived"
TABS = ROOT / "tabs"
FIGS = ROOT / "figs"

# Both vectors are copied from GMMDiffusion/Main_models_1_3.m in the authors'
# package. TMonths is the number of months BSS had operated in each village
# by the end of the take-up data; it appears nowhere in the Stata files.
VILLAGES = [1, 2, 3, 4, 6, 9, 12, 15, 19, 20, 21, 23, 24, 25, 29, 31, 32, 33, 36]
VILLAGES += [39, 42, 43, 45, 46, 47, 48, 50, 51, 52, 55, 57, 59, 60, 62, 64, 65]
VILLAGES += [67, 68, 70, 71, 72, 73, 75]
MONTHS = [31, 35, 15, 35, 13, 2, 32, 5, 31, 35, 31, 29, 19, 22, 25, 25, 23, 23, 24]
MONTHS += [25, 26, 24, 17, 16, 17, 13, 19, 20, 20, 19, 22, 14, 12, 15, 10, 19, 18]
MONTHS += [18, 19, 19, 19, 17, 17]
assert len(VILLAGES) == len(MONTHS) == 43

# The paper's model uses a qN of 0.05 and a qP of 0.35 (Table 1).
Q_NONPARTICIPANT = 0.05
Q_PARTICIPANT = 0.35

# Common horizon for the headline check; the authors' own T averages 6.56.
COMMON_T = 6
HORIZONS = range(2, 11)

CONTROLS = ["numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders"]


def trimesters(months):
    """The authors' period count: ceil(months / 4) + 1 (Main_models_1_3.m)."""
    return int(np.ceil(months / 4)) + 1


def load_cross_section():
    return pd.read_stata(STATA / "cross_sectional.dta").astype(
        {"village": int, "numHH": float}
    )


def load_village(k):
    """Household network, leader flags, take-up and covariates for the k-th village.

    The adjacency matrices in adjacencymatrix.mat are already restricted to the
    giant component; the CSVs cover all households, so they are subset with the
    inGiant flags, as the Matlab code does.
    """
    v = VILLAGES[k]
    adjacency = np.asarray(_adjacency()[k, 0], dtype=float)
    giant = np.loadtxt(NETS / f"inGiant{v}.csv").astype(bool)
    leader = np.loadtxt(NETS / f"HHhasALeader{v}.csv")[:, 1].astype(bool)[giant]
    takeup = np.loadtxt(NETS / f"MF{v}.csv").astype(bool)[giant]
    covariates = np.loadtxt(NETS / f"hhcovariates{v}.csv")[:, :6][giant]
    assert adjacency.shape[0] == giant.sum() == len(leader)
    return adjacency, leader, takeup, covariates


_ADJ = None


def _adjacency():
    global _ADJ
    if _ADJ is None:
        _ADJ = sio.loadmat(NETS / "adjacencymatrix.mat")["X"]
    return _ADJ
