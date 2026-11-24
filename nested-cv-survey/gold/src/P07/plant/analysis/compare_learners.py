import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge

CANDIDATES = {
    "ridge": lambda: Ridge(alpha=5.0),
    "trees": lambda: ExtraTreesRegressor(n_estimators=40, min_samples_leaf=3, random_state=0, n_jobs=1),
    "krr": lambda: KernelRidge(alpha=1.0, kernel="rbf", gamma=0.05),
}


def make_folds(n, K, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def mse(m, X, y):
    return np.mean((y - m.predict(X)) ** 2)


def fit_pair_table(X, y, fold_id):
    K = fold_id.max() + 1
    table = [[None] * K for _ in range(K)]
    for lo in range(K):
        for hi in range(lo + 1, K):
            keep = (fold_id != lo) & (fold_id != hi)
            table[lo][hi] = {name: make().fit(X[keep], y[keep]) for name, make in CANDIDATES.items()}
    return table


def compare_learners(X, y, fold_id):
    K = fold_id.max() + 1
    table = fit_pair_table(X, y, fold_id)
    selected, nested_loss = [], []
    per_learner = {name: [] for name in CANDIDATES}
    for v in range(K):
        val = {name: np.mean([mse(table[min(v, j)][max(v, j)][name], X[fold_id == j], y[fold_id == j])
                              for j in range(K) if j != v]) for name in CANDIDATES}
        pick = min(val, key=val.get)
        tr, te = fold_id != v, fold_id == v
        refits = {name: make().fit(X[tr], y[tr]) for name, make in CANDIDATES.items()}
        for name, m in refits.items():
            per_learner[name].append(mse(m, X[te], y[te]))
        selected.append(pick)
        nested_loss.append(mse(refits[pick], X[te], y[te]))
    return {"selected": selected, "nested_error": float(np.mean(nested_loss)),
            "learner_error": {k: float(np.mean(v)) for k, v in per_learner.items()}}


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    X = rng.uniform(-2, 2, size=(500, 5))
    y = np.sin(2 * X[:, 0]) + X[:, 1] * X[:, 2] + rng.normal(scale=0.3, size=500)
    print(compare_learners(X, y, make_folds(500, 5, seed=2)))
