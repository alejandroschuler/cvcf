import numpy as np
from sklearn.linear_model import Ridge

LINES = [(0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 0), (5, 6, 1), (6, 0, 2)]


def make_folds(n, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % 7)


def nested_fano(X, y, fold_id, alphas=(0.1, 10.0, 1000.0)):
    fitted = {}

    def line_fit(li, alpha):
        if (li, alpha) not in fitted:
            keep = ~np.isin(fold_id, LINES[li])
            fitted[(li, alpha)] = Ridge(alpha=alpha).fit(X[keep], y[keep])
        return fitted[(li, alpha)]

    losses, picks = [], []
    for v in range(7):
        score = {a: [] for a in alphas}
        for li, line in enumerate(LINES):
            if v not in line:
                continue
            val = np.isin(fold_id, [f for f in line if f != v])
            for a in alphas:
                m = line_fit(li, a)
                score[a].append(np.mean((y[val] - m.predict(X[val])) ** 2))
        best = min(alphas, key=lambda a: np.mean(score[a]))
        tr, te = fold_id != v, fold_id == v
        m = Ridge(alpha=best).fit(X[tr], y[tr])
        picks.append(best)
        losses.append(np.mean((y[te] - m.predict(X[te])) ** 2))
    return {"alpha": picks, "test_error": float(np.mean(losses))}


if __name__ == "__main__":
    rng = np.random.default_rng(9)
    X = rng.normal(size=(700, 15))
    y = X[:, :3].sum(axis=1) + rng.normal(size=700)
    print(nested_fano(X, y, make_folds(700, seed=2)))
