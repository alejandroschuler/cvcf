"""Nested resampling error of a lasso on the cohort data."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Lasso
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import GridSearchCV, KFold, PredefinedSplit

ALPHAS = [0.01, 0.1, 1.0]


def nested_mse(X, y, n_folds=5, alphas=ALPHAS, seed=0):
    X = np.asarray(X)
    y = np.asarray(y)
    fold_id = np.empty(len(y), dtype=int)
    outer = KFold(n_splits=n_folds, shuffle=True, random_state=seed)
    for k, (_, test) in enumerate(outer.split(X)):
        fold_id[test] = k

    errors, chosen = [], []
    for k in range(n_folds):
        train = np.flatnonzero(fold_id != k)
        test = np.flatnonzero(fold_id == k)
        inner = PredefinedSplit(test_fold=fold_id[train])
        search = GridSearchCV(
            Lasso(max_iter=20000),
            {"alpha": alphas},
            cv=inner,
            scoring="neg_mean_squared_error",
        )
        search.fit(X[train], y[train])
        pred = search.predict(X[test])
        errors.append(mean_squared_error(y[test], pred))
        chosen.append(search.best_params_["alpha"])
    return np.array(errors), chosen


if __name__ == "__main__":
    cohort = pd.read_csv("data/processed/cohort.csv")
    y = cohort.pop("sbp_change").to_numpy()
    X = cohort.to_numpy(dtype=float)
    mse, chosen = nested_mse(X, y)
    print("test MSE per fold:", np.round(mse, 3))
    print("mean:", mse.mean().round(3), "alphas:", chosen)
