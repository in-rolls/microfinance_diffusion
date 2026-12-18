import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

root = Path("data/raw/datav4.0")
mat = root / "Matlab Replication"
net = mat / "India Networks"
source = (mat / "GMMDiffusion/Main_models_1_3.m").read_text()


def vector(name):
    values = re.search(rf"^{name} = \[(.*?)\]", source, re.M)[1]
    return np.array(
        [
            i
            for a, b in re.findall(r"(\d+)(?::(\d+))?", values)
            for i in range(int(a), int(b or a) + 1)
        ]
    )


ids = vector("vills")
months = vector("TMonths")
T = (months + 3) // 4 + 1
data = (
    pd.read_stata(root / "Stata Replication/data/cross_sectional.dta")
    .astype(float)
    .set_index("village")
)
assert sorted(data.index) == list(ids) and len(set(ids)) == 43
data = data.loc[ids]
graphs = []
rates = []
for v, A in zip(ids, loadmat(net / "adjacencymatrix.mat")["X"].ravel(), strict=True):

    def read(name):
        return np.loadtxt(net / f"{name}{v}.csv")

    mask = read("inGiant").astype(bool)
    leader = read("HHhasALeader")[:, 1].astype(bool)
    y = read("MF")
    rates.append(
        [
            y[~leader].mean(),
            y[mask & ~leader].mean(),
            len(y),
            mask.sum(),
            leader.mean(),
            leader[mask].mean(),
        ]
    )
    assert mask.sum() == len(A) and np.array_equal(A, A.T)
    assert np.isin(A, [0, 1]).all() and connected_components(csr_matrix(A))[0] == 1
    graphs.append(
        (
            csr_matrix(A, dtype=float),
            leader[mask],
            y[mask],
            read("hhcovariates")[mask, :6],
        )
    )
