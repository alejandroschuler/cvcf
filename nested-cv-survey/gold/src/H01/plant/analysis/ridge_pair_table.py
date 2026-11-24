import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error

ALPHAS = [0.1, 10.0, 1000.0]


def fit_pair(X, y, fold, v, j, alpha, cache):
    # Inner model for outer fold v with fold j as the validation fold.
    # The cache keeps one entry per (v, j, alpha) so that a model is not
    # refitted if the same combination is requested again.
    key = (v, j, alpha)
    if key not in cache:
        rows = (fold != v) & (fold != j)
        cache[key] = Ridge(alpha=alpha).fit(X[rows], y[rows])
    return cache[key]


def nested_ridge_error(X, y, n_folds=5, alphas=ALPHAS, seed=0, cache=None):
    cache = {} if cache is None else cache
    fold = np.random.default_rng(seed).permutation(len(y)) % n_folds
    out = []
    for v in range(n_folds):
        val_err = {}
        for alpha in alphas:
            errs = []
            for j in range(n_folds):
                if j == v:
                    continue
                model = fit_pair(X, y, fold, v, j, alpha, cache)
                errs.append(mean_squared_error(y[fold == j], model.predict(X[fold == j])))
            val_err[alpha] = np.mean(errs)
        best = min(val_err, key=val_err.get)
        # Final model for outer fold v uses all folds except v.
        final = Ridge(alpha=best).fit(X[fold != v], y[fold != v])
        out.append(mean_squared_error(y[fold == v], final.predict(X[fold == v])))
    return np.array(out)


if __name__ == "__main__":
    rng = np.random.default_rng(10)
    X = rng.normal(size=(400, 40))
    beta = np.r_[np.ones(5), np.zeros(35)]
    y = X @ beta + rng.normal(size=400)
    print(nested_ridge_error(X, y).round(3))
