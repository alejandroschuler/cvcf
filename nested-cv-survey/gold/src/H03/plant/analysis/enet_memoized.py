import numpy as np
from joblib import Memory
from sklearn.linear_model import ElasticNet
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import KFold

memory = Memory("cache/enet_fits", verbose=0)

L1_RATIOS = [0.2, 0.6, 1.0]


@memory.cache
def fit_enet(X_train, y_train, l1_ratio):
    return ElasticNet(alpha=0.05, l1_ratio=l1_ratio, max_iter=5000).fit(X_train, y_train)


def test_errors(X, y, n_folds=5, l1_ratios=L1_RATIOS, seed=0):
    outer = KFold(n_splits=n_folds, shuffle=True, random_state=seed)
    out = []
    for k, (train, test) in enumerate(outer.split(X)):
        X_tr, y_tr = X[train], y[train]
        inner = KFold(n_splits=n_folds - 1, shuffle=True, random_state=100 + k)
        score = {}
        for r in l1_ratios:
            errs = []
            for a, b in inner.split(X_tr):
                model = fit_enet(X_tr[a], y_tr[a], r)
                errs.append(mean_squared_error(y_tr[b], model.predict(X_tr[b])))
            score[r] = np.mean(errs)
        best = min(score, key=score.get)
        final = fit_enet(X_tr, y_tr, best)
        out.append(mean_squared_error(y[test], final.predict(X[test])))
    return np.array(out)


if __name__ == "__main__":
    rng = np.random.default_rng(12)
    X = rng.normal(size=(500, 25))
    y = X[:, :4].sum(axis=1) + rng.normal(size=500)
    print(test_errors(X, y).round(3))
