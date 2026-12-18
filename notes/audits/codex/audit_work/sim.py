import sys

import numpy as np
from raw import graphs, ids
from scipy.optimize import root
from scipy.special import expit


def design(z):
    return np.column_stack([np.ones(len(z)), z])


x = design(np.vstack([z[l] for _, l, _, z in graphs]))
y = np.concatenate([a[l] for _, l, a, _ in graphs])
fit = root(lambda b: x.T @ (y - expit(x @ b)), np.zeros(7))
print(len(y), fit.x, fit.fun)
assert fit.success
seed = int(sys.argv[1])
rng = np.random.default_rng(seed)
out = []
for v, (A, l, _, z) in zip(ids, graphs):
    p = expit(design(z) @ fit.x)
    paths = np.zeros(10)
    for i in np.where(l)[0]:
        state = np.zeros((1000, len(l)), np.int8)
        fresh = np.zeros_like(state, bool)
        fresh[:, i] = True
        for t in range(10):
            state[fresh] = 1 + (rng.random(state.shape) < p)[fresh].astype(np.int8)
            paths[t] += np.count_nonzero(state == 2)
            # Count informed neighbors by adoption status.
            misses = (A @ np.log([1, 0.95, 0.65])[state].T).T
            fresh = (state == 0) & (rng.random(state.shape) < 1 - np.exp(misses))
    out.append(paths / (1000 * l.sum() * len(l)))
    print(v, out[-1][5], flush=True)
np.savetxt(f"audit_work/sim{seed}.txt", out)
