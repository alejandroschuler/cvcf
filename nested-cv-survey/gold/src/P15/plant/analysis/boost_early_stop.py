import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

MAX_STAGES = 150
PARTNER = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4}


def make_folds(n, K=6, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def nested_boost_error(X, y, fold_id):
    K = int(fold_id.max()) + 1
    fits = {}
    test_loss, stages = [], []
    for v in range(K):
        w = PARTNER[v]
        key = frozenset((v, w))
        # Folds v and its partner w are left out together, so the stage curve
        # of fold v is read off the same boosted model that serves fold w.
        if key not in fits:
            keep = (fold_id != v) & (fold_id != w)
            fits[key] = GradientBoostingRegressor(
                n_estimators=MAX_STAGES, max_depth=3, learning_rate=0.1, subsample=1.0,
                random_state=0).fit(X[keep], y[keep])
        hold = fold_id == w
        curve = [np.mean((y[hold] - p) ** 2) for p in fits[key].staged_predict(X[hold])]
        best = int(np.argmin(curve)) + 1
        keep = fold_id != v
        final = GradientBoostingRegressor(n_estimators=best, max_depth=3, learning_rate=0.1,
                                          random_state=0).fit(X[keep], y[keep])
        te = fold_id == v
        stages.append(best)
        test_loss.append(np.mean((y[te] - final.predict(X[te])) ** 2))
    return {"n_stages": stages, "test_error": float(np.mean(test_loss))}


if __name__ == "__main__":
    rng = np.random.default_rng(6)
    X = rng.normal(size=(600, 10))
    y = X[:, 0] * X[:, 1] + np.sin(X[:, 2]) + rng.normal(scale=0.5, size=600)
    print(nested_boost_error(X, y, make_folds(600, 6, seed=1)))
