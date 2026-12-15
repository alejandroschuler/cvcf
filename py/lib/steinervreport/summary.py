"""The excess variance of the Steiner and hybrid schemes over rerandomized nested CV, by design, aim and channel.

The estimators of the channels are described in steinerv.channels.
"""
import numpy as np
import pandas as pd

from steinerv.channels import AIMS, SCHEMES


def summarize(df):
    """One row per (design, aim): the excess of each scheme over rerandomized CV, by channel.

    Every value is a percentage of Var_std(psi_hat), the variance of one run of
    rerandomized nested CV, with a Monte Carlo SE from the spread over datasets.
    The cross channel centers the rerandomized estimates at the other split's
    estimate on the same dataset for aim (a), whose variance is mostly data
    variance, and at the grand mean for aim (c), whose variance is mostly split
    variance. The split share is W / Var_std, W being the mean variance over the
    splits of one dataset. For m > 2 the columns diff_* give Steiner minus
    hybrid, with SEs from the paired differences.
    """
    out = []
    for (n, V, m, a), d in df.groupby(["n", "V", "m", "aim"], sort=False):
        d = d.sort_values(["rep", "split"])
        n_splits = d.split.nunique()
        T = {k: np.stack(d[f"T_{k}"].to_numpy()) for k in SCHEMES}
        Tsd = T["rerandomized"]
        psi = Tsd.mean(1)
        var_std = psi.var(ddof=1)
        by_rep = psi.reshape(-1, n_splits)
        W = by_rep.var(1, ddof=1).mean()
        if AIMS[a][0] == "a":
            h = np.repeat(by_rep.sum(1, keepdims=True), n_splits, 1)
            h = ((h - by_rep) / (n_splits - 1)).ravel()
        else:
            h = np.full_like(psi, psi.mean())
        row = dict(n=n, V=V, m=m, Vp=(V - 1) // (m - 1), aim=a, datasets=len(by_rep), splits=n_splits,
                   var_std=var_std, split_share=W / var_std)
        others = Tsd.sum(1, keepdims=True) - Tsd - (V - 1) * h[:, None]
        per = {}
        for k, tag in (("steiner", "st"), ("hybrid", "hy")):
            r = T[k] - Tsd
            parts = dict(
                shared=(r.sum(1) ** 2 - (r ** 2).sum(1)) / V**2,
                cross=2 * (r * others).sum(1) / V**2,
            )
            parts["total"] = parts["shared"] + parts["cross"]
            per[tag] = parts
            for name, x in parts.items():
                xr = x.reshape(-1, n_splits).mean(1)
                row[f"{tag}_{name}"] = 100 * xr.mean() / var_std
                row[f"{tag}_{name}_se"] = 100 * xr.std(ddof=1) / np.sqrt(len(xr)) / var_std
        for name in ("shared", "cross", "total"):
            x = (per["st"][name] - per["hy"][name]).reshape(-1, n_splits).mean(1)
            row[f"diff_{name}"] = 100 * x.mean() / var_std
            row[f"diff_{name}_se"] = 100 * x.std(ddof=1) / np.sqrt(len(x)) / var_std
        out.append(row)
    return pd.DataFrame(out)
