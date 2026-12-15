"""The study: data-generating processes, learner grids, scenarios and one cell.

A cell is one dataset (block, design, rep). For each of S random splits it runs
nested CV twice on the same outer partition: once with Steiner/aligned inner folds
and once with standard inner folds drawn anew. Every statistic of the block is
computed from the same fits.

Blocks:
  "reg"  regression data; aims (a) tuned error and (c) Bates nested CV.
  "ate1" causal data with moderate overlap; aim (b).
  "ate2" causal data with poor overlap; aim (b).
"""
import numpy as np

from .folds import make_split
from .learners import KNN, Library, Logistic, Ridge, Tree
from .nested import aipw, bates_ncv, nested_preds, tuned_error

VERSION = "v3"                                # bump when a DGP, grid or statistic changes
S_SPLITS = 8                                  # random splits per dataset and scheme
DESIGNS = [(3, 2), (5, 2), (10, 2), (7, 3), (13, 4)]  # (V, m); m = 2 is aligned nested CV
N0 = {"reg": 100, "ate1": 200, "ate2": 200}   # nominal n, rounded to a multiple of V
BLOCK_ID = {"reg": 1, "ate1": 2, "ate2": 3}
OVERLAP = {"ate1": 1.0, "ate2": 2.0}


def n_for(block, V):
    return V * int(round(N0[block] / V))


def expit(z):
    return 1 / (1 + np.exp(-z))


# ---------------------------------------------------------------- DGPs
# The note's equations print these constants through generated macros (emit_note.py).
COEF = (0.75, 1.25, 2.0)    # weights of the linear, sine and step components of f
P_REG, P_ATE = 5, 4          # covariates in the regression and causal DGPs
PI_X2 = 0.5                  # logit of the propensity score: overlap * (x1 - PI_X2 * x2)


def f_reg(X):
    """Regression function: a linear, a smooth and a step component (X4, X5 are noise in the
    regression DGP). The weights make ridge and a depth-2 tree nearly tie in risk at 80 rows."""
    return COEF[0] * X[:, 0] + COEF[1] * np.sin(np.pi * X[:, 1]) + COEF[2] * (X[:, 2] > 0)


def draw_reg(n, rng):
    X = rng.uniform(-1, 1, (n, P_REG))
    return X, f_reg(X) + rng.normal(size=n)


def draw_ate(n, rng, overlap):
    X = rng.uniform(-1, 1, (n, P_ATE))
    pi = expit(overlap * (X[:, 0] - PI_X2 * X[:, 1]))
    A = rng.binomial(1, pi)
    mu0 = f_reg(X)
    tau = 1 + X[:, 0]                          # ATE = 1
    Y = mu0 + A * tau + rng.normal(size=n)
    return X, A, Y


TRUE_ATE = 1.0

# ---------------------------------------------------------------- learners
# One union learner per nuisance; scenarios are column subsets of its grid.
RIDGE_L = np.logspace(-4, 3, 15)
KNN_K = [1, 2, 4, 8, 16, 32]
TREE_D = [1, 2, 3, 4, 5, 6, 8, None]
LOGIT_C = list(np.logspace(-3, 3, 7))
PI_KNN_K = [4, 8, 16, 32]
PI_TREE_D = [1, 2, 3, 4]
PI_TRUNC = 0.025

REG_UNION = Library([Ridge(RIDGE_L), KNN(KNN_K), Tree(TREE_D)])
PI_UNION = Library([Logistic(LOGIT_C, trunc=PI_TRUNC), KNN(PI_KNN_K, prob=True, trunc=PI_TRUNC),
                    Tree(PI_TREE_D, prob=True, trunc=PI_TRUNC)])


def _cols(union, prefix):
    return [i for i, g in enumerate(union.grid) if g.startswith(prefix)]


def _col(union, label):
    return union.grid.index(label)


# tuned scenarios (aims a and b): name -> columns of the union grid
TUNED = {
    "ridge": _cols(REG_UNION, "ridge"),
    "knn": _cols(REG_UNION, "knn"),
    "tree": _cols(REG_UNION, "tree"),
    "library": [_col(REG_UNION, "ridge(lam=1)"), _col(REG_UNION, "knn(k=8)"),
                _col(REG_UNION, "tree(depth=2)")],
}
TUNED_PI = {
    "ridge": _cols(PI_UNION, "logit"),
    "knn": _cols(PI_UNION, "knn"),
    "tree": _cols(PI_UNION, "tree"),
    "library": [_col(PI_UNION, "logit(C=1)"), _col(PI_UNION, "knn(k=16)"),
                _col(PI_UNION, "tree(depth=2)")],
}
# fixed settings (aim c), ordered from stable to unstable
FIXED = {
    "ols": _col(REG_UNION, "ridge(lam=0.0001)"),
    "knn(k=8)": _col(REG_UNION, "knn(k=8)"),
    "tree(depth=2)": _col(REG_UNION, "tree(depth=2)"),
    "tree(full)": _col(REG_UNION, "tree(depth=None)"),
}


# ---------------------------------------------------------------- one cell
def run_cell(block, V, m, rep):
    """All splits of one dataset under both schemes. Returns a list of row dicts."""
    n = n_for(block, V)
    data_rng = np.random.default_rng([BLOCK_ID[block], n, rep])
    if block == "reg":
        X, y = draw_reg(n, data_rng)
    else:
        X, A, Y = draw_ate(n, data_rng, OVERLAP[block])
    rows = []
    for s in range(S_SPLITS):
        for kind in ("steiner", "standard"):
            # same seed for both kinds: the outer partition is drawn first, so it is shared
            split = make_split(n, V, m, kind, np.random.default_rng([BLOCK_ID[block], n, rep, V, m, s]))
            base = dict(block=block, V=V, m=m, n=n, rep=rep, s=s, kind=kind)
            if block == "reg":
                pr = nested_preds(split, X, y, REG_UNION)
                for name, cols in TUNED.items():
                    est, ch = tuned_error(pr, y, cols)
                    rows.append({**base, "aim": "a", "scenario": name, "stat": "err", "value": est,
                                 "choice": ",".join(map(str, ch))})
                for name, g in FIXED.items():
                    c = bates_ncv(pr, y, g)
                    for k, val in c.items():
                        rows.append({**base, "aim": "c", "scenario": name, "stat": k, "value": val,
                                     "choice": ""})
            else:
                p1 = nested_preds(split, X, Y, REG_UNION, train_mask=A == 1)
                p0 = nested_preds(split, X, Y, REG_UNION, train_mask=A == 0)
                pp = nested_preds(split, X, A.astype(float), PI_UNION)
                for name in TUNED:
                    est, se = aipw(p1, p0, pp, A, Y, TUNED[name], TUNED_PI[name])
                    rows.append({**base, "aim": "b", "scenario": name, "stat": "ate", "value": est,
                                 "choice": ""})
                    rows.append({**base, "aim": "b", "scenario": name, "stat": "ate_se", "value": se,
                                 "choice": ""})
    return rows
