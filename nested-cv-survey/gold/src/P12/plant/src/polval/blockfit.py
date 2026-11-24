"""Cross-fitted value of a treatment rule in a randomized trial.

Block b is the outer evaluation block.  The ridge penalty of the outcome
model is chosen on the other blocks j, with a model trained without b and j.
The fit is a plain function of the training arrays and the penalty, and it is
wrapped in a joblib cache.  The blocks (b, j) and (j, b) give identical
training arrays, so the cache returns the stored model the second time.
"""
import numpy as np
from joblib import Memory
from sklearn.linear_model import Ridge


def assign_blocks(n, n_blocks, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_blocks)


def _design(X, a):
    return np.column_stack([X, a, X * a[:, None]])


def fit_outcome(X_tr, a_tr, y_tr, alpha):
    return Ridge(alpha=alpha).fit(_design(X_tr, a_tr), y_tr)


def policy_value(X, a, y, block_id, rule, e, cache_dir, alphas=(0.1, 10.0, 1000.0)):
    B = int(block_id.max()) + 1
    cached_fit = Memory(cache_dir, verbose=0).cache(fit_outcome)
    scores = np.zeros(len(y))
    chosen = []
    for b in range(B):
        err = {}
        for alpha in alphas:
            tot = []
            for j in range(B):
                if j == b:
                    continue
                keep = (block_id != b) & (block_id != j)
                m = cached_fit(X[keep], a[keep], y[keep], alpha)
                idx = block_id == j
                tot.append(np.mean((y[idx] - m.predict(_design(X[idx], a[idx]))) ** 2))
            err[alpha] = np.mean(tot)
        best = min(err, key=err.get)
        chosen.append(best)
        m = fit_outcome(X[block_id != b], a[block_id != b], y[block_id != b], best)
        te = block_id == b
        pol = rule(X[te]).astype(float)
        mu = m.predict(_design(X[te], pol))
        w = (a[te] == pol) / np.where(pol == 1, e[te], 1 - e[te])
        scores[te] = mu + w * (y[te] - mu)
    return {"value": scores.mean(), "se": scores.std(ddof=1) / np.sqrt(len(y)), "alphas": chosen}
