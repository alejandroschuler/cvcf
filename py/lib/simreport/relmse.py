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

# The rows of the comparison, in the order of the results table (`tab:sim`):
# key -> (design, learners, average over all splits of each dataset)
CONDITIONS = {
    "base": ("base", "full", False),
    "steiner": ("steiner13", "full", False),
    "large": ("n2000", "full", False),
    "stable": ("base", "stable", False),
    "compute": ("base", "full", True),
}


def estimates(df, condition):
    """One row per run, with columns (aim, scheme): the estimate of the condition."""
    design, learners, average = CONDITIONS[condition]
    sub = df[(df.design == design) & (df.learners == learners)]
    if not average:
        sub = sub[sub.split == 0]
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
