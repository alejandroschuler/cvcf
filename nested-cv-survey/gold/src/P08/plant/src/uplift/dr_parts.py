"""DR-learner with nested cross-fitting over data parts.

Rows are split into K parts.  For outer part v, the second-stage regression
is trained on the other parts and predicts the effect on part v.  The pseudo-
outcomes for a part j (j != v) need nuisance models that saw neither j nor v.
The nuisance fit that leaves out parts j and k is the same for the pair
(outer v = j, inner k) and for the pair (outer v = k, inner j).  So it is
fitted once for each unordered pair and kept in a table.
"""
import itertools

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Lasso, LogisticRegression


def assign_parts(n, n_parts, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_parts)


def _with_arm(X, a):
    return np.column_stack([X, a])


def nuisance_table(X, a, y, part_id):
    K = int(part_id.max()) + 1
    table = [[None] * K for _ in range(K)]
    for j, k in itertools.combinations(range(K), 2):
        keep = (part_id != j) & (part_id != k)
        outcome = GradientBoostingRegressor(n_estimators=50, max_depth=2, random_state=0)
        outcome.fit(_with_arm(X[keep], a[keep]), y[keep])
        propensity = LogisticRegression(max_iter=500).fit(X[keep], a[keep])
        entry = {}
        for p in (j, k):
            rows = part_id == p
            m1 = outcome.predict(_with_arm(X[rows], np.ones(rows.sum())))
            m0 = outcome.predict(_with_arm(X[rows], np.zeros(rows.sum())))
            ps = np.clip(propensity.predict_proba(X[rows])[:, 1], 0.05, 0.95)
            entry[p] = (m0, m1, ps)
        table[j][k] = entry
    return table


def pseudo_outcome(a, y, nuis):
    m0, m1, ps = nuis
    mu_a = np.where(a == 1, m1, m0)
    return m1 - m0 + (a - ps) / (ps * (1 - ps)) * (y - mu_a)


def dr_learner(X, a, y, part_id, penalty=0.01):
    K = int(part_id.max()) + 1
    table = nuisance_table(X, a, y, part_id)
    tau_hat = np.zeros(len(y))
    psi_sum = np.zeros(len(y))
    for v in range(K):
        psi = np.zeros(len(y))
        for j in range(K):
            if j == v:
                continue
            rows = part_id == j
            nuis = table[min(v, j)][max(v, j)][j]
            psi[rows] = pseudo_outcome(a[rows], y[rows], nuis)
        train, test = part_id != v, part_id == v
        second = Lasso(alpha=penalty, max_iter=5000).fit(X[train], psi[train])
        tau_hat[test] = second.predict(X[test])
        psi_sum += psi
    psi_bar = psi_sum / (K - 1)
    ate = psi_bar.mean()
    se = psi_bar.std(ddof=1) / np.sqrt(len(y))
    return {"tau_hat": tau_hat, "ate": ate, "se": se}
