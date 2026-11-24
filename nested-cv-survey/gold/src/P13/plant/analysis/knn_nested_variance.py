import pickle
from pathlib import Path

import numpy as np
from sklearn.neighbors import KNeighborsRegressor


def make_folds(n, K, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def load_or_fit(cache_dir, X, y, fold_id, v, j, k):
    lo, hi = sorted((v, j))
    path = Path(cache_dir) / f"knn_{lo}_{hi}_k{k}.pkl"
    if path.exists():
        with open(path, "rb") as fh:
            return pickle.load(fh)
    keep = (fold_id != lo) & (fold_id != hi)
    model = KNeighborsRegressor(n_neighbors=k).fit(X[keep], y[keep])
    with open(path, "wb") as fh:
        pickle.dump(model, fh)
    return model


def nested_error_ci(X, y, fold_id, cache_dir, ks=(3, 10, 30)):
    K = int(fold_id.max()) + 1
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    outer, inner = np.zeros(K), np.zeros(K)
    for v in range(K):
        inner_loss = {}
        for k in ks:
            errs = []
            for j in range(K):
                if j == v:
                    continue
                m = load_or_fit(cache_dir, X, y, fold_id, v, j, k)
                held = fold_id == j
                errs.append(np.mean((y[held] - m.predict(X[held])) ** 2))
            inner_loss[k] = np.mean(errs)
        best = min(inner_loss, key=inner_loss.get)
        inner[v] = inner_loss[best]
        m = KNeighborsRegressor(n_neighbors=best).fit(X[fold_id != v], y[fold_id != v])
        held = fold_id == v
        outer[v] = np.mean((y[held] - m.predict(X[held])) ** 2)
    est = outer.mean()
    mse = np.mean((inner - outer) ** 2)
    return {"estimate": est, "ci": (est - 1.96 * np.sqrt(mse), est + 1.96 * np.sqrt(mse))}


if __name__ == "__main__":
    rng = np.random.default_rng(8)
    X = rng.normal(size=(600, 4))
    y = np.cos(X[:, 0]) + X[:, 1] + rng.normal(scale=0.4, size=600)
    print(nested_error_ci(X, y, make_folds(600, 5, seed=3), "cache/knn_pairs"))
