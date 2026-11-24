"""Cross-fitted estimate of the effect on the treated in a randomized trial.

The treatment probability e is known from the design.  Only the control
outcome model mu0 is needed.  Its tree depth is chosen inside each outer
training set by using each other group j as the validation set.
"""
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

DEPTHS = (1, 2, 3)


def assign_groups(n, n_groups, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_groups)


def _features(X, a):
    return np.column_stack([X, a])


def _boost(depth):
    return GradientBoostingRegressor(n_estimators=60, max_depth=depth,
                                     learning_rate=0.1, random_state=0)


def _held_out_pair(cache, X, a, y, group_id, g1, g2, depth):
    # The key is the sorted pair of left-out groups, so the fit that leaves
    # out (v, j) is the same object as the fit that leaves out (j, v).
    key = (tuple(sorted((g1, g2))), depth)
    if key not in cache:
        train = (group_id != g1) & (group_id != g2)
        cache[key] = _boost(depth).fit(_features(X[train], a[train]), y[train])
    return cache[key]


def estimate_att(X, a, y, group_id, e, depths=DEPTHS):
    G = int(group_id.max()) + 1
    cache = {}
    resid = np.zeros(len(y))
    chosen = []
    for v in range(G):
        scores = {}
        for depth in depths:
            losses = []
            for j in range(G):
                if j == v:
                    continue
                fit = _held_out_pair(cache, X, a, y, group_id, v, j, depth)
                ctrl = (group_id == j) & (a == 0)
                pred = fit.predict(_features(X[ctrl], a[ctrl]))
                losses.append(np.mean((y[ctrl] - pred) ** 2))
            scores[depth] = np.mean(losses)
        best = min(scores, key=scores.get)
        chosen.append(best)
        train, test = group_id != v, group_id == v
        final = _boost(best).fit(_features(X[train], a[train]), y[train])
        mu0 = final.predict(_features(X[test], np.zeros(test.sum())))
        wt = np.where(a[test] == 1, 1.0, -e[test] / (1 - e[test]))
        resid[test] = wt * (y[test] - mu0)
    p1 = a.mean()
    att = resid.sum() / a.sum()
    se = np.std((resid - att * a) / p1, ddof=1) / np.sqrt(len(y))
    return {"att": att, "se": se, "depths": chosen}
