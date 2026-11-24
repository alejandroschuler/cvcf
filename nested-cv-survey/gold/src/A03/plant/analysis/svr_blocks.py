"""Error of an RBF support vector regression with a tuned cost."""
import numpy as np
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

COSTS = [0.1, 1.0, 10.0]


def block_labels(n, n_blocks, seed):
    return np.random.default_rng(seed).permutation(n) % n_blocks


def error_by_block(X, y, n_blocks=5, costs=COSTS, seed=7):
    block_id = block_labels(len(y), n_blocks, seed)
    mse, picked = [], []
    for b in range(n_blocks):
        train = np.flatnonzero(block_id != b)
        test = np.flatnonzero(block_id == b)
        inside = block_id[train]
        splits = [
            (np.flatnonzero(inside != j), np.flatnonzero(inside == j))
            for j in range(n_blocks)
            if j != b
        ]
        search = GridSearchCV(
            Pipeline([("scale", StandardScaler()), ("svr", SVR(kernel="rbf"))]),
            {"svr__C": costs},
            cv=splits,
            scoring="neg_mean_squared_error",
        )
        search.fit(X[train], y[train])
        resid = y[test] - search.predict(X[test])
        mse.append(np.mean(resid ** 2))
        picked.append(search.best_params_["svr__C"])
    return np.array(mse), picked


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X = rng.uniform(-3, 3, size=(500, 4))
    y = np.sin(X[:, 0]) + 0.3 * X[:, 1] ** 2 + rng.normal(scale=0.4, size=500)
    mse, picked = error_by_block(X, y)
    print(mse.round(3), picked)
