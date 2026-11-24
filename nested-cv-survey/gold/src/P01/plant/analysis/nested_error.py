"""Nested error estimate for ridge regression on the lipid panel."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


def make_folds(n, K, seed=0):
    rng = np.random.default_rng(seed)
    return rng.permutation(np.arange(n) % K)


def nested_error(X, y, fold_id, alpha=1.0):
    K = int(fold_id.max()) + 1
    inner = np.full((K, K), np.nan)
    for v in range(K):
        for j in range(v + 1, K):
            train = (fold_id != v) & (fold_id != j)
            fit = Ridge(alpha=alpha).fit(X[train], y[train])
            for a, b in ((v, j), (j, v)):
                held = fold_id == b
                inner[a, b] = np.mean((y[held] - fit.predict(X[held])) ** 2)
    outer = np.empty(K)
    for v in range(K):
        train = fold_id != v
        held = fold_id == v
        fit = Ridge(alpha=alpha).fit(X[train], y[train])
        outer[v] = np.mean((y[held] - fit.predict(X[held])) ** 2)
    inner_est = np.nanmean(inner, axis=1)
    cv_err = outer.mean()
    mse_hat = np.mean((inner_est - outer) ** 2)
    half = 1.96 * np.sqrt(mse_hat)
    return {"cv_error": cv_err, "inner_error": inner_est.mean(),
            "mse_of_estimate": mse_hat, "ci": (cv_err - half, cv_err + half)}


if __name__ == "__main__":
    panel = pd.read_csv("data/processed/lipid_panel.csv")
    y = panel.pop("ldl").to_numpy()
    X = panel.to_numpy(dtype=float)
    res = nested_error(X, y, make_folds(len(y), 10, seed=2024), alpha=2.0)
    print(res)
