"""The relative difference of the CPU times of Steiner and rerandomized nested CV, by condition.

T = (t_steiner - t_rerand) / t_rerand, with t the mean over runs of the CPU
time of a run: drawing the folds, the nested fits and the three estimates, on
every split of the dataset that the condition uses.
"""
import numpy as np
import pandas as pd

from .relmse import CONDITIONS


def times(df, condition):
    """One row per run, one column per scheme: the CPU time of the run, summed over its splits."""
    design, learners, average = CONDITIONS[condition]
    sub = df[(df.design == design) & (df.learners == learners)]
    if not average:
        sub = sub[sub.split == 0]
    return sub.groupby(["rep", "scheme"]).cpu_time.sum().unstack("scheme")


def rel_time(t):
    """T for one condition, its delta-method Monte Carlo standard error, and the number of runs."""
    s, r = t["steiner"].to_numpy(), t["rerandomized"].to_numpy()
    T = s.mean() / r.mean() - 1
    se = np.std(s - (1 + T) * r, ddof=1) / np.sqrt(len(s)) / r.mean()
    return T, se, len(s)


def table(df):
    """T and its standard error, in percent, for every condition."""
    out = []
    for cond in CONDITIONS:
        T, se, R = rel_time(times(df, cond))
        out.append(dict(condition=cond, T=100 * T, se=100 * se, runs=R))
    return pd.DataFrame(out)
