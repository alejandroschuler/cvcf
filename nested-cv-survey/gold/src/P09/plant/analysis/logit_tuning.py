from functools import lru_cache

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss


def make_folds(n, K, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def nested_logloss(X, y, fold_id, Cs=(0.01, 0.1, 1.0)):
    K = int(fold_id.max()) + 1
    members = [np.flatnonzero(fold_id == f) for f in range(K)]

    @lru_cache(maxsize=None)
    def pair_loss(a, b, C):
        train = ~np.isin(fold_id, (a, b))
        fit = LogisticRegression(C=C, max_iter=500).fit(X[train], y[train])
        return tuple(log_loss(y[members[g]], fit.predict_proba(X[members[g]])[:, 1], labels=[0, 1])
                     for g in (a, b))

    def inner(v, j, C):
        a, b = sorted((v, j))
        return pair_loss(a, b, C)[int(j == b)]

    chosen = [min(Cs, key=lambda C: np.mean([inner(v, j, C) for j in range(K) if j != v]))
              for v in range(K)]

    def outer(v):
        fit = LogisticRegression(C=chosen[v], max_iter=500).fit(X[fold_id != v], y[fold_id != v])
        return log_loss(y[members[v]], fit.predict_proba(X[members[v]])[:, 1], labels=[0, 1])

    losses = list(map(outer, range(K)))
    return {"C": chosen, "fold_logloss": losses, "test_error": float(np.mean(losses))}


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    X = rng.normal(size=(700, 12))
    y = rng.binomial(1, 1 / (1 + np.exp(-(X[:, 0] - X[:, 1]))))
    print(nested_logloss(X, y, make_folds(700, 5, seed=9)))
