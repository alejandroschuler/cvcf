import numpy as np
import pandas as pd
from itertools import islice
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, train_test_split


def staged_mse(model, X, y):
    return np.array([np.mean((y - p) ** 2) for p in model.staged_predict(X)])


def fit_outcome_model(Z, y, seed):
    Z_fit, Z_stop, y_fit, y_stop = train_test_split(
        Z, y, test_size=0.2, random_state=seed
    )
    gbm = GradientBoostingRegressor(
        n_estimators=500, learning_rate=0.05, max_depth=3, subsample=0.8, random_state=seed
    )
    gbm.fit(Z_fit, y_fit)
    best = int(np.argmin(staged_mse(gbm, Z_stop, y_stop)))
    return gbm, best + 1


def predict_at(gbm, n_stages, Z):
    return next(islice(gbm.staged_predict(Z), n_stages - 1, None))


def crossfit_ate(X, a, y, n_folds=5, seed=0):
    Z = np.column_stack([X, a])
    scores = np.zeros(len(y))
    folds = KFold(n_splits=n_folds, shuffle=True, random_state=seed)
    for k, (train, test) in enumerate(folds.split(X)):
        gbm, n_stages = fit_outcome_model(Z[train], y[train], seed + k)
        ps = LogisticRegression(max_iter=1000).fit(X[train], a[train])
        e = np.clip(ps.predict_proba(X[test])[:, 1], 0.02, 0.98)
        m1 = predict_at(gbm, n_stages, np.column_stack([X[test], np.ones(len(test))]))
        m0 = predict_at(gbm, n_stages, np.column_stack([X[test], np.zeros(len(test))]))
        at = a[test]
        scores[test] = m1 - m0 + at * (y[test] - m1) / e - (1 - at) * (y[test] - m0) / (1 - e)
    return scores.mean(), scores.std(ddof=1) / np.sqrt(len(y))


if __name__ == "__main__":
    d = pd.read_csv("data/processed/registry_extract.csv")
    a = d["treated"].to_numpy(dtype=float)
    y = d["outcome"].to_numpy()
    X = d.drop(columns=["treated", "outcome"]).to_numpy(dtype=float)
    est, se = crossfit_ate(X, a, y, n_folds=5, seed=1)
    print(f"ATE = {est:.3f} (se {se:.3f})")
