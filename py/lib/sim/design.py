"""The data-generating process (`eq:sim-dgp`), the learner libraries, and one simulated dataset.

A dataset of a design is drawn once and then split several times. Each split
k draws one outer partition, shared by the Steiner and the rerandomized
schemes, and each scheme then draws its inner folds. Split 0 is the run of
the design; the later splits of the base design are the extra repetitions of
the equal-compute comparison.
"""
import numpy as np

from .folds import make_split
from .learners import Library, Logistic, Ridge, Tree
from .nested import aipw, cv_mse, nested_fits, tuned_error

# ---------------------------------------------------------------- DGP
P = 5            # covariates
LIN = 0.75       # coefficient of x1 in the outcome regression
SINE = 1.8       # coefficient of sin(3 x2) in the outcome regression
EFFECT = 2.0     # step of the outcome regression with the treatment; the ATE
PI_SLOPE = 2.0   # logit of the propensity score: PI_SLOPE * (x1 - x2 / 2)


def expit(t):
    return 1 / (1 + np.exp(-t))


def outcome_mean(X, a, sine=SINE):
    return LIN * X[:, 0] + sine * np.sin(3 * X[:, 1]) + EFFECT * a


def propensity(X):
    return expit(PI_SLOPE * (X[:, 0] - X[:, 1] / 2))


def draw(n, rng, sine=SINE):
    X = rng.uniform(-1, 1, (n, P))
    A = rng.binomial(1, propensity(X))
    Y = outcome_mean(X, A, sine) + rng.normal(size=n)
    return X, A, Y


# ---------------------------------------------------------------- learners
RIDGE_L = np.logspace(-4, 3, 15)
TREE_D = [1, 2, 3, 4, 5, 6]
LOGIT_C = list(np.logspace(-3, 3, 7))
PI_TREE_D = [1, 2, 3, 4]
PI_TRUNC = 0.025

# Outcome regression of Y on (X, A). OLS is fit only for aim (c) with stable learners.
MU_LIB = Library([Ridge(RIDGE_L), Ridge([0.0], name="ols"), Tree(TREE_D)])
PI_LIB = Library([Logistic(LOGIT_C, trunc=PI_TRUNC), Tree(PI_TREE_D, prob=True, trunc=PI_TRUNC)])

LEARNERS = {
    # name: (outcome columns to tune over, propensity columns to tune over, fixed column of aim c)
    "full": (np.concatenate([MU_LIB.cols("ridge"), MU_LIB.cols("tree")]),
             np.arange(len(PI_LIB.grid)), MU_LIB.col("tree(depth=2)")),
    "stable": (MU_LIB.cols("ridge"), PI_LIB.cols("logit"), MU_LIB.col("ols(lam=0)")),
}
TREE_COLS = set(MU_LIB.cols("tree").tolist())
PI_TREE_COLS = set(PI_LIB.cols("tree").tolist())

# ---------------------------------------------------------------- designs
# Runs (datasets) of each design. A pilot of 2000 runs put the Monte Carlo
# standard error of the relative MSE difference below 250/sqrt(RUNS)
# percentage points in every condition and aim.
RUNS = 100_000

# splits: the number of splits of each dataset under each scheme
DESIGNS = {
    "base": dict(n=200, V=5, m=2, splits={"steiner": 5, "rerandomized": 3}, learners=["full", "stable"]),
    "steiner13": dict(n=200, V=13, m=4, splits={"steiner": 1, "rerandomized": 1}, learners=["full"]),
    "n2000": dict(n=2000, V=5, m=2, splits={"steiner": 1, "rerandomized": 1}, learners=["full"]),
}


def run_dataset(design, rep, sine=SINE):
    """All splits of one dataset of `design`. Returns one dict per (scheme, split, learners).

    The data seed depends on n and rep only, so the base and steiner13 designs
    share their datasets.
    """
    d = DESIGNS[design]
    n, V, m = d["n"], d["V"], d["m"]
    X, A, Y = draw(n, np.random.default_rng([n, rep]), sine)
    Z = np.column_stack([X, A])
    views = [Z, np.column_stack([X, np.ones(n)]), np.column_stack([X, np.zeros(n)])]
    Af = A.astype(float)
    rows = []
    for scheme, n_splits in d["splits"].items():
        for k in range(n_splits):
            split = make_split(n, V, m, scheme, np.random.default_rng([n, rep, V, m, k]))
            mu = nested_fits(split, Z, Y, MU_LIB, views)
            pi = nested_fits(split, X, Af, PI_LIB, [X])
            for name in d["learners"]:
                cols_mu, cols_pi, g = LEARNERS[name]
                err, chosen = tuned_error(mu, Y, cols_mu)
                ate, chosen_pi = aipw(mu, pi, A, Y, cols_mu, cols_pi)
                rows.append(dict(
                    design=design, rep=rep, scheme=scheme, split=k, learners=name,
                    err=err, ate=ate, cvmse=cv_mse(mu, Y, g),
                    tree_share=np.mean([c in TREE_COLS for c in chosen]),
                    pi_tree_share=np.mean([c in PI_TREE_COLS for c in chosen_pi]),
                ))
    return rows


def run_runs(design, start, stop):
    """Runs start, ..., stop - 1 of `design`, as one data frame."""
    import pandas as pd

    return pd.DataFrame([r for rep in range(start, stop) for r in run_dataset(design, rep)])
