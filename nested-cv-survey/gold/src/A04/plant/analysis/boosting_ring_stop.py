import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_squared_error

MAX_STAGES = 400


def fold_labels(n, n_folds, seed):
    return np.random.default_rng(seed).permutation(n) % n_folds


def boosted_test_error(X, y, n_folds=6, seed=11):
    """Test error of gradient boosting with the number of stages picked on a holdout fold."""
    fold = fold_labels(len(y), n_folds, seed)
    errors, stages = [], []
    for v in range(n_folds):
        # Ring: outer fold v borrows the next fold as its early-stopping set.
        h = (v + 1) % n_folds
        fit_rows = (fold != v) & (fold != h)
        stop_rows = fold == h
        gbm = GradientBoostingRegressor(
            n_estimators=MAX_STAGES, learning_rate=0.1, max_depth=3, random_state=seed
        )
        gbm.fit(X[fit_rows], y[fit_rows])
        stop_err = [
            mean_squared_error(y[stop_rows], p) for p in gbm.staged_predict(X[stop_rows])
        ]
        best = int(np.argmin(stop_err)) + 1

        # Refit on every row outside fold v with the chosen number of stages.
        train = fold != v
        final = GradientBoostingRegressor(
            n_estimators=best, learning_rate=0.1, max_depth=3, random_state=seed
        )
        final.fit(X[train], y[train])
        errors.append(mean_squared_error(y[fold == v], final.predict(X[fold == v])))
        stages.append(best)
    return np.array(errors), stages


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    X = rng.normal(size=(900, 8))
    y = X[:, 0] * X[:, 1] + np.abs(X[:, 2]) + rng.normal(scale=0.7, size=900)
    err, stages = boosted_test_error(X, y)
    print("mse per fold", err.round(3))
    print("stages chosen", stages)
