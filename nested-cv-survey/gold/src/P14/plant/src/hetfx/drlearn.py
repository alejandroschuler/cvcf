import pickle
from itertools import combinations
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge


def assign_chunks(n, n_chunks, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_chunks)


def _stash(path, build):
    if path.exists():
        return pickle.loads(path.read_bytes())
    obj = build()
    path.write_bytes(pickle.dumps(obj))
    return obj


def pair_nuisances(X, a, y, chunk_id, lo, hi, cache_dir):
    keep = (chunk_id != lo) & (chunk_id != hi)
    Xa = np.column_stack([X, a])
    outcome = _stash(Path(cache_dir) / f"outcome_{lo}_{hi}.pkl",
                     lambda: RandomForestRegressor(n_estimators=25, min_samples_leaf=5, random_state=0)
                     .fit(Xa[keep], y[keep]))
    prop = _stash(Path(cache_dir) / f"propensity_{lo}_{hi}.pkl",
                  lambda: LogisticRegression(max_iter=500).fit(X[keep], a[keep]))
    out = {}
    for c in (lo, hi):
        r = chunk_id == c
        m1 = outcome.predict(np.column_stack([X[r], np.ones(r.sum())]))
        m0 = outcome.predict(np.column_stack([X[r], np.zeros(r.sum())]))
        out[c] = (m0, m1, np.clip(prop.predict_proba(X[r])[:, 1], 0.05, 0.95))
    return out


def dr_learner(X, a, y, chunk_id, cache_dir, penalty=1.0):
    C = int(chunk_id.max()) + 1
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    pairs = {(lo, hi): pair_nuisances(X, a, y, chunk_id, lo, hi, cache_dir)
             for lo, hi in combinations(range(C), 2)}
    tau_hat, psi_sum = np.zeros(len(y)), np.zeros(len(y))
    for v in range(C):
        psi = np.zeros(len(y))
        for j in set(range(C)) - {v}:
            r = chunk_id == j
            m0, m1, ps = pairs[tuple(sorted((v, j)))][j]
            mu = np.where(a[r] == 1, m1, m0)
            psi[r] = m1 - m0 + (a[r] - ps) / (ps * (1 - ps)) * (y[r] - mu)
        tr, te = chunk_id != v, chunk_id == v
        tau_hat[te] = Ridge(alpha=penalty).fit(X[tr], psi[tr]).predict(X[te])
        psi_sum += psi
    bar = psi_sum / (C - 1)
    return {"tau_hat": tau_hat, "ate": bar.mean(), "se": bar.std(ddof=1) / np.sqrt(len(y))}
