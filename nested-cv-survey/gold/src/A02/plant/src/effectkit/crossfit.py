import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV, GroupKFold

LEAF_GRID = [3, 10, 30]


def assign_folds(n, n_folds, rng):
    """Random fold label (0..n_folds-1) for every row, with near-equal sizes."""
    return rng.permutation(n) % n_folds


def tune_outcome_model(X_train, y_train, fold_train, grid=LEAF_GRID, seed=0):
    # The inner validation sets are the other outer folds: GroupKFold with
    # one group per remaining outer fold holds out each of them once and
    # trains on the rest, so no new random split is drawn here.
    n_groups = len(np.unique(fold_train))
    search = GridSearchCV(
        RandomForestRegressor(n_estimators=40, random_state=seed),
        {"min_samples_leaf": grid},
        cv=GroupKFold(n_splits=n_groups),
        scoring="neg_mean_squared_error",
    )
    search.fit(X_train, y_train, groups=fold_train)
    return search.best_estimator_


def aipw_crossfit(X, treat, y, n_folds=5, p_treat=0.5, seed=0):
    """Cross-fitted AIPW estimate of the average treatment effect.

    The trial randomizes with a known probability, so only the outcome
    model is learned.  It is fitted on (X, treatment) and evaluated at
    both treatment values for the rows of the held-out fold.
    """
    rng = np.random.default_rng(seed)
    n = len(y)
    fold = assign_folds(n, n_folds, rng)
    Z = np.column_stack([X, treat])
    psi = np.empty(n)
    for k in range(n_folds):
        train = fold != k
        test = ~train
        # Outer folds other than k are passed on as the groups of the inner search.
        model = tune_outcome_model(Z[train], y[train], fold[train], seed=seed)
        m1 = model.predict(np.column_stack([X[test], np.ones(test.sum())]))
        m0 = model.predict(np.column_stack([X[test], np.zeros(test.sum())]))
        a = treat[test]
        psi[test] = (
            m1 - m0
            + a * (y[test] - m1) / p_treat
            - (1 - a) * (y[test] - m0) / (1 - p_treat)
        )
    est = psi.mean()
    se = psi.std(ddof=1) / np.sqrt(n)
    return est, se
