"""The data-generating process (`eq:sim-dgp`), the learner libraries, and one simulated dataset.

A dataset of a design is drawn once and then split several times. Each split
k draws one outer partition, shared by the Steiner and the rerandomized
schemes, and each scheme then draws its inner folds. Split 0 is the run of
the design; the later splits of the base design are the extra repetitions of
the equal-compute comparison.

Each library of learners is fit on its own, and each row records the CPU time
of its split: drawing the folds, the nested fits and the three estimates.
"""
import time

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

# Outcome regression of Y on (X, A), and the propensity score. Each set of
# learners has its own libraries, so the time of a run counts only its own fits.
# OLS is fit only for aim (c) with stable learners.
MU_FULL = Library([Ridge(RIDGE_L), Tree(TREE_D)])
MU_STABLE = Library([Ridge(RIDGE_L), Ridge([0.0], name="ols")])
PI_FULL = Library([Logistic(LOGIT_C, trunc=PI_TRUNC), Tree(PI_TREE_D, prob=True, trunc=PI_TRUNC)])
PI_STABLE = Library([Logistic(LOGIT_C, trunc=PI_TRUNC)])

LEARNERS = {
    # name: (outcome library, propensity library, outcome columns to tune over, fixed column of aim c)
    # The propensity score is tuned over every column of its library.
    "full": (MU_FULL, PI_FULL, np.arange(len(MU_FULL.grid)), MU_FULL.col("tree(depth=2)")),
    "stable": (MU_STABLE, PI_STABLE, MU_STABLE.cols("ridge"), MU_STABLE.col("ols(lam=0)")),
}


def tree_share(lib, chosen):
    """The share of the chosen columns of `lib` that are trees."""
    return np.mean([lib.grid[c].startswith("tree") for c in chosen])

# ---------------------------------------------------------------- designs
# Runs (datasets) of each design. A pilot of 2000 runs put the Monte Carlo
# standard error of the relative MSE difference below 250/sqrt(RUNS)
# percentage points in every condition and aim.
RUNS = 100_000

# splits: the number of splits of each dataset under each scheme
DESIGNS = {
    "base": dict(n=200, V=5, m=2, splits={"steiner": 5, "rerandomized": 3}, learners=["full", "stable"]),
    "steiner13": dict(n=200, V=13, m=4, splits={"steiner": 1, "rerandomized": 1}, learners=["full"]),
    # aligned CV, the system S(2, 2, 13), with V' = 12 inner folds
    "aligned13": dict(n=200, V=13, m=2, splits={"steiner": 1, "rerandomized": 1}, learners=["full"]),
    "n2000": dict(n=2000, V=5, m=2, splits={"steiner": 1, "rerandomized": 1}, learners=["full"]),
}


def run_dataset(design, rep, sine=SINE):
    """All splits of one dataset of `design`. Returns one dict per (scheme, split, learners).

    The data seed depends on n and rep only, so the designs with n = 200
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
            for name in d["learners"]:
                mu_lib, pi_lib, cols_mu, g = LEARNERS[name]
                t0 = time.process_time()
                # Seeded by the split alone, so every set of learners gets the same folds.
                split = make_split(n, V, m, scheme, np.random.default_rng([n, rep, V, m, k]))
                mu = nested_fits(split, Z, Y, mu_lib, views)
                pi = nested_fits(split, X, Af, pi_lib, [X])
                err, chosen = tuned_error(mu, Y, cols_mu)
                ate, chosen_pi = aipw(mu, pi, A, Y, cols_mu, np.arange(len(pi_lib.grid)))
                cvmse = cv_mse(mu, Y, g)
                cpu = time.process_time() - t0
                rows.append(dict(
                    design=design, rep=rep, scheme=scheme, split=k, learners=name,
                    err=err, ate=ate, cvmse=cvmse, cpu_time=cpu,
                    tree_share=tree_share(mu_lib, chosen),
                    pi_tree_share=tree_share(pi_lib, chosen_pi),
                ))
    return rows


def run_runs(design, start, stop):
    """Runs start, ..., stop - 1 of `design`, as one data frame."""
    import pandas as pd

    return pd.DataFrame([r for rep in range(start, stop) for r in run_dataset(design, rep)])
