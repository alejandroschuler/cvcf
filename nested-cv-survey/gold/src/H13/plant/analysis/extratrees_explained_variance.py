import numpy as np
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GridSearchCV, KFold

GRID = {"max_features": [0.3, 0.6, 1.0], "min_samples_leaf": [1, 5, 15]}


def explained_variance(X, y, n_folds=5, seed=0):
    base = ExtraTreesRegressor(n_estimators=100, random_state=seed)

    # Step 1: choose the settings once, on the full sample.  The search has
    # its own 5-fold split and is finished before any cross-fitting starts.
    search = GridSearchCV(base, GRID, cv=5, scoring="neg_mean_squared_error")
    search.fit(X, y)
    best = search.best_params_

    # Step 2: cross-fit with those settings held fixed.  Each fold refits the
    # model on its training rows and predicts the held-out rows.
    pred = np.empty(len(y))
    for train, test in KFold(n_folds, shuffle=True, random_state=seed + 1).split(X):
        model = clone(base).set_params(**best).fit(X[train], y[train])
        pred[test] = model.predict(X[test])

    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    return r2, best


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    X = rng.normal(size=(800, 12))
    y = np.where(X[:, 0] > 0, X[:, 1], -X[:, 1]) + rng.normal(scale=0.5, size=800)
    r2, best = explained_variance(X, y)
    print(f"cross-fitted R2 = {r2:.3f}, settings = {best}")
