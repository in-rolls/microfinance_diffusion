import re
from pathlib import Path

import numpy as np
import pandas as pd
from raw import T, data, graphs, ids, months, rates, root
from scipy.sparse.linalg import eigsh
from scipy.stats import norm, t

code = Path("scripts/common.py").read_text()
for name, vector in zip(["VILLAGES", "MONTHS"], [ids, months]):
    copied = [
        int(i)
        for row in re.findall("^" + name + r".*?\[(.*?)\]", code, re.M)
        for i in re.findall(r"\d+", row)
    ]
    assert np.array_equal(copied, vector)
print("alignment", len(ids), months.min(), months.max(), T.min(), T.mean(), T.max())
y = data.mf.values
all_y, gc_y, n, g, frac, gfrac = np.array(rates).T
print(
    "outcome",
    y.mean(),
    max(abs(y - all_y)),
    max(abs(y - gc_y)),
    max(abs(n - data.numHH)),
    max(abs(frac - data.fractionLeaders)),
)
controls = []
for prefix in "numHH sav shg fracGM fractionLeader".split():
    (col,) = [c for c in data if c.startswith(prefix)]
    controls.append(col)
print(controls, data[controls].min().values, data[controls].max().values)
base = np.column_stack([np.ones(len(y)), data[controls]])


def score(prefix):
    (name,) = [key for key in data if key.startswith(prefix)]
    return data[name].values


deg, e, b, k, a, d, h, c = map(
    score, "degree eigen between bonacich decay diffusion close communication".split()
)
standard = [deg, e, b, k, a, h]
dc = []
ev = []
for (A, l, _, _), period in zip(graphs, T):
    val, vec = eigsh(A, k=1, which="LA", v0=np.ones(len(l)))
    ev.append(abs(vec[:, 0]))
    step = np.ones(len(l))
    paths = []
    for _ in range(10):
        step = A @ step / val[0]
        paths.append(step)
    dc.append(np.cumsum(paths, axis=0))


def leaders(scores):
    return np.array([s[l].mean(axis=0) for s, (_, l, _, _) in zip(scores, graphs)])


def relative(scores):
    return leaders([s / s.mean(axis=0) for s in scores])


own = [s[period - 1] for s, period in zip(dc, T)]
fixed = leaders([s.T for s in dc]).T
rd, reig = relative(own), relative(ev)
r6 = relative([s[5] for s in dc])


def cor(u, v):
    return np.corrcoef(u, v)[0, 1]


print(
    "max gaps DC EV degree",
    max(abs(leaders(own) - d)),
    max(abs(leaders(ev) - e)),
    max(abs(leaders([A @ np.ones(len(l)) for A, l, _, _ in graphs]) - deg)),
)
print(
    "correlations",
    cor(c, months),
    cor(d, T),
    cor(e, 1 / np.sqrt(g)),
    cor(e, 1 / np.sqrt(n)),
)
print("log R2", *[cor(np.log(z), np.log(T)) ** 2 for z in [c, d]])
print("ratios", cor(rd, reig), cor(rd, r6))


def fit(*cols, adjust=base, keep=ids > 0, outcome=y):
    design = np.column_stack([adjust, *cols])[keep]
    obs = outcome[keep]
    inv = np.linalg.pinv(design)
    coef = inv @ obs
    residual = obs - design @ coef
    lev = (design * inv.T).sum(1)
    df = len(obs) - len(coef)
    assert np.linalg.matrix_rank(design) == len(coef)

    def se(errors):
        return np.linalg.norm(inv * errors, axis=1)

    robust = se(residual) * np.sqrt(len(obs) / df)
    hc3 = se(residual / (1 - lev))
    return (
        coef[-len(cols) :],
        robust[-len(cols) :],
        1 - residual @ residual / (len(obs) * obs.var()),
        hc3[-len(cols) :],
        np.sqrt(np.mean((residual / (1 - lev)) ** 2)),
        df,
        lev.max(),
    )


def show(name, *cols, **opts):
    beta, se, r, alt, cv, df, lev = fit(*cols, **opts)
    print(
        name,
        " ".join(f"{x:.5f}({z:.5f})" for x, z in zip(beta, se) if len(cols)),
        f"R2={r:.5f} LOO={cv:.5f} h={lev:.3f}",
        (
            f"sd={100*beta[0]*cols[0][opts.get('keep', ids > 0)].std(ddof=1):.3f} "
            f"p(z,t,HC3t)={2*norm.sf(abs(beta[0]/se[0])):.4f},"
            f"{2*t.sf(abs(beta[0]/se[0]), df):.4f},"
            f"{2*t.sf(abs(beta[0]/alt[0]), df):.4f}"
            if cols
            else ""
        ),
    )


for label, cols in zip(
    "base C D E deg T CT DT ET D6 rdT reT col3 col4 allT".split(),
    [
        [],
        [c],
        [d],
        [e],
        [deg],
        [T],
        [c, T],
        [d, T],
        [e, T],
        [fixed[5]],
        [rd, T],
        [reig, T],
        [c, *standard],
        [d, *standard],
        [T, *standard],
    ],
):
    show(label, *cols)
for i in range(1, 10):
    show(f"D{i+1}", fixed[i])
for label, z in zip(["T", "M", "logM", "logT"], [T, months, np.log(months), np.log(T)]):
    for name, w in zip(
        ["C", "D", "E", "rd", "re", "r6", "D6"], [c, d, e, rd, reig, r6, fixed[5]]
    ):
        show(label + name, w, z)
for name, w in zip(
    ["C", "D", "E", "rd", "re", "r6", "D6"], [c, d, e, rd, reig, r6, fixed[5]]
):
    show("omit9" + name, w, T, keep=ids != 9)
    show("gc" + name, w, T, outcome=gc_y)
    results = [fit(w, T, keep=ids != v) for v in ids]
    print(
        "deletions",
        name,
        sum(abs(u[0][0] / u[1][0]) < 1.96 for u in results),
        np.ptp([u[0][0] for u in results]),
    )
for w in [rd, reig, r6]:
    show("both", w, e, T)
show("E vs D", e, d, T)
show("E vs C", e, c, T)
rng = np.random.default_rng(20130726)
draws = np.array(
    [
        [
            rng.choice(s, l.sum(), replace=False).mean()
            for s, (_, l, _, _) in zip(own, graphs)
        ]
        for _ in range(2000)
    ]
)
for adjust in [base[:, :1], base, np.column_stack([base, T])]:

    def stat(w):
        beta, se, *_ = fit(w, adjust=adjust)
        return beta[0] / se[0]

    values = np.array(list(map(stat, draws)))
    actual = stat(leaders(own))
    print(
        "placebo",
        adjust.shape[1],
        actual,
        np.median(values),
        np.mean(values < actual),
        np.mean(values > 1.96),
        np.mean(abs(values) > t.ppf(0.975, 42 - adjust.shape[1])),
    )
files = [Path(f"audit_work/sim{seed}.txt") for seed in (20130726, 20130727)]
for file in files:
    scores = np.loadtxt(file)
    simulated = scores[np.arange(len(y)), T - 1]
    print(file, cor(simulated, c), max(abs(simulated - c)))
    for period, w in enumerate(scores.T, 1):
        show(f"C{period}", w)
    show("C6T", scores[:, 5], T)
for z in [months, np.log(months), np.log(T)]:
    show("time", z)
show("r6 alone", r6)
show("diff vs rel", rd, reig, T)
for name, w in zip(["C", "D", "E", "rd", "re"], [c, d, e, rd, reig]):
    show(name + "+all", w, *([deg, b, k, a, h] if name == "E" else standard), T)
for v, (A, l, _, _), expected in zip(ids, graphs, deg):
    raw = A @ np.ones(len(l))
    if abs(raw[l].mean() - expected) > 0.001:
        print("degree", v, expected, raw[l].mean(), raw.mean(), l.sum())
panel = (
    pd.read_stata(root / "Stata Replication/data/panel.dta")
    .pivot(index="village", columns="t", values="dynamicMF_empirical")
    .loc[ids]
)
print("panel", np.array_equal(panel.count(axis=1), T), panel.count().values)
final = panel.ffill(axis=1).iloc[:, -1]
print(
    "panel gaps",
    max(abs(final - y)),
    max(abs(final - [take.mean() for _, _, take, _ in graphs])),
)
for j in [2, 4, 6]:
    outcome = panel[j].values
    for name, w in zip(
        ["D", "rd", "E", "re"],
        [fixed[j - 1], relative([s[j - 1] for s in dc]), e, reig],
    ):
        show("panel" + str(j) + name, w, keep=np.isfinite(outcome), outcome=outcome)
for z in [np.log(months), np.log(T)]:
    show("logomit9", d, z, keep=ids != 9)
show("raw degree", leaders([A @ np.ones(len(l)) for A, l, _, _ in graphs]))
show("T omit9", T, keep=ids != 9)
show("D omit9", d, keep=ids != 9)
show("C omit9", c, keep=ids != 9)
for z in [rd, reig]:
    print(
        "fragile",
        [
            (v, round(float(u[0][0] / u[1][0]), 2))
            for v in ids
            if abs((u := fit(z, T, keep=ids != v))[0][0] / u[1][0]) < 1.96
        ],
    )
for file in files:
    scores = np.loadtxt(file)

    def residual(w):
        return w - base @ np.linalg.lstsq(base, w, rcond=None)[0]

    print(file, "panel B", cor(residual(scores[:, 5]), residual(y)))
    for j in [2, 4, 6]:
        outcome = panel[j].values
        show(
            "panel" + str(j) + "C",
            scores[:, j - 1],
            keep=np.isfinite(outcome),
            outcome=outcome,
        )
print(
    "max t exact",
    np.array_equal(
        pd.read_stata(root / "Stata Replication/data/panel.dta")
        .groupby("village")
        .t.max()
        .loc[ids],
        T,
    ),
)
print("panel length", np.array_equal(panel.count(axis=1), T))
print(
    "final all gap",
    max(
        abs(
            final
            - (
                np.array(
                    [
                        np.loadtxt(
                            root / f"Matlab Replication/India Networks/MF{v}.csv"
                        ).mean()
                        for v in ids
                    ]
                )
            )
        )
    ),
)
print("second seed r", cor(*[np.loadtxt(f)[:, 5] for f in files]))
for label, scores in zip(["D", "E", "D6"], [own, ev, [s[5] for s in dc]]):
    means = np.array([s.mean() for s in scores])
    show(label + " difference", leaders(scores) - means, T)
    show(
        label + " nonleader ratio",
        leaders(scores)
        / np.array([s[~l].mean() for s, (_, l, _, _) in zip(scores, graphs)]),
        T,
    )
    show(label + " mean", means, T)
for i in [0, 5, 42]:
    print(
        ids[i],
        months[i],
        T[i],
        y[i],
        all_y[i],
        gc_y[i],
        d[i],
        leaders(own)[i],
        c[i],
        np.loadtxt(files[0])[i, T[i] - 1],
    )
for file in files:
    paths = np.loadtxt(file)
    actual = paths[np.arange(len(y)), T - 1]
    for label, est in zip(
        ["all", "ex seed", "ex seed renorm", "one earlier"],
        [
            actual,
            actual - paths[:, 0],
            (actual - paths[:, 0]) * g / (g - 1),
            paths[np.arange(len(y)), T - 2],
        ],
    ):
        gap = est - c
        print(
            label,
            "positive",
            sum(gap > 0),
            "mean",
            gap.mean(),
            "rmse",
            np.mean(gap**2) ** 0.5,
            "max",
            max(abs(gap)),
        )
    show("C6 ex seed", (paths[:, 5] - paths[:, 0]) * g / (g - 1))
    show("C6 ex seed no renorm", paths[:, 5] - paths[:, 0])
show("omit9 C6", np.loadtxt(files[0])[:, 5], keep=ids != 9)
# A unique horizon has no within-horizon comparison.
repeat = np.bincount(T)[T] > 1
levels = np.unique(T[repeat])
within = np.column_stack([base, T[:, None] == levels[1:]])
print("repeated T", levels, repeat.sum())
for name, w in zip(["D", "C", "E", "rd", "re"], [d, c, e, rd, reig]):
    show("same T " + name, w, adjust=within, keep=repeat)
