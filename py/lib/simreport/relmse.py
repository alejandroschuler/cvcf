"""The relative difference of the MSEs of Steiner and rerandomized nested CV, by condition and aim.

D = (E[(psi_steiner - psi)^2] - E[(psi_rerand - psi)^2]) / E[(psi_rerand - psi)^2],
with each expectation a mean over runs. For the tuned error and the MSE of
CV, psi has no closed form, and the mean of all the estimates of the
condition, under both schemes, stands in for it.
"""
import numpy as np
import pandas as pd

from sim.design import EFFECT

AIMS = ["err", "ate", "cvmse"]
TRUTH = {"ate": EFFECT}

ONE = {"steiner": 1, "rerandomized": 1}

# The rows of the comparison, in the order of the results table (`tab:sim`):
# key -> (design, learners, number of splits of each dataset that each scheme averages)
# The base design stores five Steiner splits of each dataset, and the
# repetition row averages the first four of them.
CONDITIONS = {
    "base": ("base", "full", ONE),
    "steiner": ("steiner13", "full", ONE),
    "folds": ("aligned13", "full", ONE),
    "large": ("n2000", "full", ONE),
    "stable": ("base", "stable", ONE),
    "repetition": ("base", "full", {"steiner": 4, "rerandomized": 3}),
}


def condition_rows(df, condition):
    """The rows of the condition: its design and learners, and the first splits of each scheme."""
    design, learners, splits = CONDITIONS[condition]
    sub = df[(df.design == design) & (df.learners == learners)]
    sub = sub[sub.split < sub.scheme.map(splits)]
    count = sub.groupby(["rep", "scheme"]).size().unstack("scheme")
    assert all((count[s] == k).all() for s, k in splits.items()), f"{condition}: a run lacks splits {splits}"
    return sub


def estimates(df, condition):
    """One row per run, with columns (aim, scheme): the estimate of the condition."""
    sub = condition_rows(df, condition)
    return sub.groupby(["rep", "scheme"])[AIMS].mean().unstack("scheme")


def rel_diff(est, aim):
    """D for one aim, its delta-method Monte Carlo standard error, and the number of runs."""
    s, r = est[(aim, "steiner")].to_numpy(), est[(aim, "rerandomized")].to_numpy()
    psi = TRUTH.get(aim, np.mean(np.concatenate([s, r])))
    u = (s - psi) ** 2 - (r - psi) ** 2
    w = (r - psi) ** 2
    D = u.mean() / w.mean()
    se = np.std(u - D * w, ddof=1) / np.sqrt(len(u)) / w.mean()
    return D, se, len(u)


def table(df):
    """D and its standard error, in percent, for every condition and aim."""
    out = []
    for cond in CONDITIONS:
        est = estimates(df, cond)
        for aim in AIMS:
            D, se, R = rel_diff(est, aim)
            out.append(dict(condition=cond, aim=aim, D=100 * D, se=100 * se, runs=R))
    return pd.DataFrame(out)
