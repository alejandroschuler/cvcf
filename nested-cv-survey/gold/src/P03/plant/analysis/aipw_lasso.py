from itertools import combinations

import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import Lasso


def make_folds(n, K, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % K)


def design(X, a):
    return np.column_stack([X, a, X * a[:, None]])


def pair_losses(X, a, y, fold_id, pair, alpha):
    v, j = pair
    train = (fold_id != v) & (fold_id != j)
    fit = Lasso(alpha=alpha, max_iter=5000).fit(design(X[train], a[train]), y[train])
    sq = lambda f: np.mean((y[fold_id == f] - fit.predict(design(X[fold_id == f], a[fold_id == f]))) ** 2)
    return {(v, j, alpha): sq(j), (j, v, alpha): sq(v)}


def crossfit_aipw(X, a, y, fold_id, e=0.5, alphas=(0.01, 0.05, 0.2)):
    K = int(fold_id.max()) + 1
    results = Parallel(n_jobs=1)(
        delayed(pair_losses)(X, a, y, fold_id, pair, alpha)
        for pair in combinations(range(K), 2) for alpha in alphas)
    table = {key: val for r in results for key, val in r.items()}
    best = [min(alphas, key=lambda al: np.mean([table[(v, j, al)] for j in range(K) if j != v]))
            for v in range(K)]

    def scores(v):
        tr, te = fold_id != v, fold_id == v
        fit = Lasso(alpha=best[v], max_iter=5000).fit(design(X[tr], a[tr]), y[tr])
        m1 = fit.predict(design(X[te], np.ones(te.sum())))
        m0 = fit.predict(design(X[te], np.zeros(te.sum())))
        at, yt = a[te], y[te]
        mu_a = np.where(at == 1, m1, m0)
        return m1 - m0 + (at / e - (1 - at) / (1 - e)) * (yt - mu_a)

    psi = np.concatenate(list(map(scores, range(K))))
    return {"ate": psi.mean(), "se": psi.std(ddof=1) / np.sqrt(len(psi)), "alphas": best}


if __name__ == "__main__":
    rng = np.random.default_rng(7)
    n, p = 800, 20
    X = rng.normal(size=(n, p))
    a = rng.binomial(1, 0.5, n).astype(float)
    y = X[:, 0] + 0.5 * X[:, 1] + a * (1 + 0.5 * X[:, 2]) + rng.normal(size=n)
    print(crossfit_aipw(X, a, y, make_folds(n, 5, seed=1)))
