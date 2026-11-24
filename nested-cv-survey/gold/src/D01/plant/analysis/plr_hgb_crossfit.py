import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold


def simulate(n=50_000, p=10, theta=1.5, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, p))
    a = np.sin(X[:, 0]) + 0.5 * X[:, 1] + rng.normal(size=n)
    y = theta * a + np.cos(X[:, 0]) + X[:, 2] ** 2 + rng.normal(size=n)
    return X, a, y


def plr_crossfit(X, a, y, n_folds=5, seed=0):
    res_a = np.empty(len(y))
    res_y = np.empty(len(y))
    for train, test in KFold(n_folds, shuffle=True, random_state=seed).split(X):
        g = HistGradientBoostingRegressor().fit(X[train], y[train])
        m = HistGradientBoostingRegressor().fit(X[train], a[train])
        res_y[test] = y[test] - g.predict(X[test])
        res_a[test] = a[test] - m.predict(X[test])
    theta = np.sum(res_a * res_y) / np.sum(res_a ** 2)
    psi = res_a * (res_y - theta * res_a)
    se = np.sqrt(np.mean(psi ** 2) / np.mean(res_a ** 2) ** 2 / len(y))
    return theta, se


if __name__ == "__main__":
    X, a, y = simulate(n=50_000)
    theta, se = plr_crossfit(X, a, y)
    print(f"theta = {theta:.3f} (se {se:.3f}), n = {len(y)}")
