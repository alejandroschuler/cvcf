import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedKFold

SIZES = [25, 50, 100, 200, 400]


def choose_forest_size(X, y, sizes=SIZES, n_folds=5, seed=0):
    """Pick n_estimators by K-fold log loss; returns the chosen size and the loss curve."""
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=seed)
    loss = np.zeros((n_folds, len(sizes)))
    for k, (train, val) in enumerate(skf.split(X, y)):
        # One forest per fold.  warm_start keeps the trees already grown, so going
        # from 25 to 50 trees only adds 25 new ones; the forest is never shared
        # between folds.
        forest = RandomForestClassifier(
            n_estimators=sizes[0], warm_start=True, min_samples_leaf=3, random_state=seed
        )
        for s, size in enumerate(sizes):
            forest.set_params(n_estimators=size)
            forest.fit(X[train], y[train])
            loss[k, s] = log_loss(y[val], forest.predict_proba(X[val]))
    curve = loss.mean(axis=0)
    return sizes[int(np.argmin(curve))], curve


if __name__ == "__main__":
    rng = np.random.default_rng(2)
    X = rng.normal(size=(700, 10))
    y = (X[:, 0] + X[:, 1] ** 2 + rng.normal(size=700) > 1).astype(int)
    size, curve = choose_forest_size(X, y)
    print("chosen n_estimators:", size)
    print("log loss by size:", curve.round(4))
