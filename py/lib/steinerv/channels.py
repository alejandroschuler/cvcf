"""Per-fold estimates under the three fold schemes, and the excess variance split into channels.

For an outer partition and a scheme, T_v is the per-fold estimate of outer
fold v. With one rerandomized draw on the same outer partition, let
r_v := T_x,v - T_std,v for x the Steiner or the hybrid scheme. The excess
Var_x(psi_hat) - Var_std(psi_hat) is the expectation of
    shared = V^-2 sum_{v != w} r_v r_w
    cross  = V^-2 sum_{v != w} 2 (T_std,v - h) r_w,
where h is any statistic independent of this split given the data. Both are
unbiased: given the data and the outer partition, the rerandomized inner
draws are independent across outer folds and have the conditional mean that
the scheme x has given the data and the test fold alone. The two sums are
the terms Cov(r_v, r_w) and 2 Cov(psibar_v, r_w) of the variance
proposition of the aligned-CV note (prop:var); the diagonal, whose
expectation is zero, is left out because it only adds noise.
"""
import numpy as np
import pandas as pd

from sim.design import LEARNERS, MU_LIB, draw

from .designs import make_splits, steiner_blocks

COLS_FULL = LEARNERS["full"][0]      # ridge path and tree depths: the near-tied library of the base case
COLS_RIDGE = LEARNERS["stable"][0]   # ridge path only
G_TREE = MU_LIB.col("tree(depth=2)")
G_OLS = MU_LIB.col("ols(lam=0)")

# aim -> (kind, columns): kind "a" is the error of a tuned learner, "c" the MSE of CV of one learner
AIMS = {
    "a_full": ("a", COLS_FULL),
    "a_ridge": ("a", COLS_RIDGE),
    "c_tree": ("c", G_TREE),
    "c_ols": ("c", G_OLS),
}
SCHEMES = ["steiner", "rerandomized", "hybrid"]


def inner_preds(split, Z, y, learner):
    """For each outer fold, (val_idx, val_pred): all inner validation rows and their held-out predictions.

    Each Steiner block is fit once and shared by the outer folds of the block.
    """
    n = len(y)
    G = len(learner.grid)
    cache = {}
    out = []
    for _, inner in split:
        vi, vp = [], []
        for val, train, key in inner:
            if key[0] == "blk":
                if key not in cache:
                    held = np.setdiff1d(np.arange(n), train)
                    full = np.full((n, G), np.nan)
                    full[held] = learner.fit_predict(Z[train], y[train], Z[held])
                    cache[key] = full
                pv = cache[key][val]
            else:
                pv = learner.fit_predict(Z[train], y[train], Z[val])
            vi.append(val)
            vp.append(pv)
        out.append((np.concatenate(vi), np.vstack(vp)))
    return out


def outer_preds(P, Z, y, learner):
    """For each outer fold v, the predictions on fold v of the fit to all other rows (shared by the schemes)."""
    n = len(y)
    out = []
    for test in P:
        rest = np.setdiff1d(np.arange(n), test)
        out.append(learner.fit_predict(Z[rest], y[rest], Z[test]))
    return out


def perfold(P, outer, inner, y):
    """Per-fold estimate of each aim: dict aim -> array over outer folds."""
    T = {a: np.empty(len(P)) for a in AIMS}
    for v, (test, tp, (vi, vp)) in enumerate(zip(P, outer, inner)):
        yv, yt = y[vi], y[test]
        for a, (kind, cols) in AIMS.items():
            if kind == "a":
                risk = ((yv[:, None] - vp[:, cols]) ** 2).mean(0)
                g = cols[int(np.argmin(risk))]
                T[a][v] = np.mean((yt - tp[:, g]) ** 2)
            else:
                inner_err = np.mean((yv - vp[:, cols]) ** 2)
                loss = (yt - tp[:, cols]) ** 2
                T[a][v] = (inner_err - loss.mean()) ** 2 - loss.var(ddof=1) / len(loss)
    return T


def run_dataset(n, V, m, rep, n_splits):
    """All splits of dataset rep for the design (V, m). One dict per (split, aim).

    The data seed depends on n and rep only, as in sim.design, so every design
    uses the same datasets. With m = 2 the hybrid scheme is the Steiner scheme,
    and its estimates are copied.
    """
    blocks = steiner_blocks(V, m)
    X, A, Y = draw(n, np.random.default_rng([n, rep]))
    Z = np.column_stack([X, A])
    rows = []
    for s in range(n_splits):
        P, splits = make_splits(n, V, m, np.random.default_rng([n, rep, V, m, s, 7]), blocks)
        outer = outer_preds(P, Z, Y, MU_LIB)
        T = {k: perfold(P, outer, inner_preds(sp, Z, Y, MU_LIB), Y) for k, sp in splits.items()}
        T.setdefault("hybrid", T["steiner"])
        for a in AIMS:
            rows.append(dict(n=n, V=V, m=m, rep=rep, split=s, aim=a, **{f"T_{k}": T[k][a] for k in SCHEMES}))
    return rows


def run_reps(n, V, m, start, stop, n_splits):
    return pd.DataFrame([r for rep in range(start, stop) for r in run_dataset(n, V, m, rep, n_splits)])

