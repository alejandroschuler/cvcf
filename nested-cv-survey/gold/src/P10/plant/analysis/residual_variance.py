"""Cross-fitted estimate of E[Var(Y | X)] with a stacked regression.

The data are split into parts.  For outer part v the regression of Y on X is
a non-negative blend of three learners.  The blend weights come from
predictions on the other parts j, made by learners that were trained without
parts v and j.  Those learners depend only on the unordered pair {v, j}, so
the function that fits them is cached on the two part ids in sorted order.
"""
from functools import lru_cache

import numpy as np
from scipy.optimize import nnls
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Lasso
from sklearn.svm import SVR

LEARNERS = (
    lambda: Lasso(alpha=0.02, max_iter=5000),
    lambda: ExtraTreesRegressor(n_estimators=30, min_samples_leaf=5, random_state=0, n_jobs=1),
    lambda: SVR(C=3.0),
)


def assign_parts(n, n_parts, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_parts)


def residual_variance(X, y, part_id):
    P = int(part_id.max()) + 1

    @lru_cache(maxsize=None)
    def pair_predictions(lo, hi):
        train = (part_id != lo) & (part_id != hi)
        models = [make().fit(X[train], y[train]) for make in LEARNERS]
        return {g: np.column_stack([m.predict(X[part_id == g]) for m in models]) for g in (lo, hi)}

    resid = np.zeros(len(y))
    for v in range(P):
        others = [j for j in range(P) if j != v]
        # preds on part j from the fit that leaves out v and j
        Z = np.vstack([pair_predictions(min(v, j), max(v, j))[j] for j in others])
        w, _ = nnls(Z, np.concatenate([y[part_id == j] for j in others]))
        w = w / w.sum()
        train, test = part_id != v, part_id == v
        fitted = [make().fit(X[train], y[train]) for make in LEARNERS]
        blend = np.column_stack([m.predict(X[test]) for m in fitted]) @ w
        resid[test] = (y[test] - blend) ** 2
    est = resid.mean()
    return {"sigma2": est, "se": resid.std(ddof=1) / np.sqrt(len(y))}


if __name__ == "__main__":
    rng = np.random.default_rng(2)
    X = rng.normal(size=(600, 6))
    y = X[:, 0] + np.abs(X[:, 1]) + rng.normal(scale=0.7, size=600)
    print(residual_variance(X, y, assign_parts(600, 5, seed=8)))
