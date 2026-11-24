import numpy as np
from joblib import Memory
from sklearn.linear_model import ElasticNet


def make_folds(n, K, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def _fit_enet(X_tr, y_tr, l1_ratio):
    return ElasticNet(alpha=0.05, l1_ratio=l1_ratio, max_iter=5000).fit(X_tr, y_tr)


def nested_enet(X, y, fold_id, cache_dir, l1_ratios=(0.2, 0.5, 0.9)):
    K = int(fold_id.max()) + 1
    fit_cached = Memory(cache_dir, verbose=0).cache(_fit_enet)
    losses, picked = [], []
    for v in range(K):
        score = {}
        for r in l1_ratios:
            errs = []
            for j in range(K):
                if j == v:
                    continue
                keep = (fold_id != v) & (fold_id != j)
                m = fit_cached(X[keep], y[keep], r)
                errs.append(np.mean((y[fold_id == j] - m.predict(X[fold_id == j])) ** 2))
            score[r] = np.mean(errs)
        best = min(score, key=score.get)
        picked.append(best)
        m = _fit_enet(X[fold_id != v], y[fold_id != v], best)
        losses.append(np.mean((y[fold_id == v] - m.predict(X[fold_id == v])) ** 2))
    return {"l1_ratio": picked, "test_error": float(np.mean(losses))}


if __name__ == "__main__":
    rng = np.random.default_rng(4)
    X = rng.normal(size=(500, 30))
    y = X[:, :4] @ np.array([2.0, -1.0, 1.0, 0.5]) + rng.normal(size=500)
    print(nested_enet(X, y, make_folds(500, 5, seed=6), ".cache/enet"))
