"""Summaries and figures from results/<VERSION>. Every display in the note comes from here.

For one cell (aim, scenario, block, design) let T be the statistic from one random
split. Per dataset i, W_i[kind] is the sample variance of T over the S splits (an
unbiased estimate of the split variance Var(T | D_i)), and M_i[kind] its mean.
    W[kind] = mean_i W_i[kind]                        split variance
    B       = mean over kinds of var_i(M_i) - W/S     data variance Var(E[T | D])
    total   = B + W[kind]                             Var(T) for one split
    excess  = (W[steiner] - W[standard]) / total[standard]
The means E[T | D] agree across kinds (see the note), so B is common and this excess
is also the relative change in MSE for any target that depends only on the data.
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from cvsim.study import S_SPLITS, VERSION, TUNED, FIXED  # noqa: E402

HERE = Path(__file__).parent
RES = HERE / "results" / VERSION
OUT = HERE / "output"
STAT = {"a": "err", "b": "ate", "c": "mse_hat"}
DESIGN_LABEL = {(3, 2): "aligned, V=3, V'=2", (5, 2): "aligned, V=5, V'=4", (10, 2): "aligned, V=10, V'=9",
                (7, 3): "Steiner, V=7, V'=3", (13, 4): "Steiner, V=13, V'=4"}
DESIGN_ORDER = [(3, 2), (5, 2), (10, 2), (7, 3), (13, 4)]
# categorical slots 1-5 of the dataviz reference palette, validated (light mode);
# position within a row and marker shape (aligned o, Steiner s) are secondary encodings
COLORS = {(3, 2): "#257de0", (5, 2): "#f47230", (10, 2): "#00b894", (7, 3): "#f2a600", (13, 4): "#ee7fac"}
MARKERS = {(3, 2): "o", (5, 2): "o", (10, 2): "o", (7, 3): "s", (13, 4): "s"}
BLOCK_LABEL = {"reg": "", "ate1": "moderate overlap", "ate2": "poor overlap"}
N_BOOT = 2000


def load():
    """Per-dataset files in results/<VERSION> if present, else the combined files in record/<VERSION>."""
    files = sorted(RES.glob("*/*/*.parquet")) or sorted((HERE / "record" / VERSION).glob("*.parquet"))
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    return df[df.stat == df.aim.map(STAT)]


def cost(V, m, kind):
    """Training sets fit per tuning setting: inner fits plus the V outer fits."""
    Vp = (V - 1) // (m - 1)
    return V * Vp / m + V if kind == "steiner" else V * Vp + V


def per_rep(d):
    """Per-dataset split variance and mean of T under each kind: arrays (n_rep, 2)."""
    g = d.groupby(["rep", "kind"])["value"]
    W = g.var(ddof=1).unstack()[["steiner", "standard"]]
    M = g.mean().unstack()[["steiner", "standard"]]
    return W.to_numpy(), M.to_numpy()


def components(W, M):
    w = W.mean(0)
    B = np.mean(M.var(0, ddof=1) - w / S_SPLITS)
    return w, B


def summarize_cell(W, M, V, m, rng):
    w, B = components(W, M)
    tot = B + w[1]
    c = cost(V, m, "standard") / cost(V, m, "steiner")
    est = dict(
        excess=(w[0] - w[1]) / tot,
        split_share=w[1] / tot,
        w_ratio=w[0] / w[1],
        excess_R200=(w[0] - w[1]) / 200 / (B + w[1] / 200),
        cost_ratio=c,
        equal_compute=(B + w[0] / c) / tot - 1,
        equal_compute_R200=(B + w[0] / (200 * c)) / (B + w[1] / 200) - 1,
    )
    # paired bootstrap over datasets
    n = len(W)
    boot = []
    for _ in range(N_BOOT):
        i = rng.integers(0, n, n)
        wb, Bb = components(W[i], M[i])
        boot.append(((wb[0] - wb[1]) / (Bb + wb[1]), wb[0] / wb[1], (Bb + wb[0] / c) / (Bb + wb[1]) - 1))
    boot = np.array(boot)
    est["equal_compute_lo"], est["equal_compute_hi"] = np.quantile(boot[:, 2], [0.025, 0.975])
    est["excess_lo"], est["excess_hi"] = np.quantile(boot[:, 0], [0.025, 0.975])
    est["excess_se"] = boot[:, 0].std()
    est["w_ratio_lo"], est["w_ratio_hi"] = np.quantile(boot[:, 1], [0.025, 0.975])
    est["w_ratio_se"] = boot[:, 1].std()
    est["W_std"], est["W_st"], est["B"] = w[1], w[0], B
    # the means agree: z of the mean paired difference of M
    dm = M[:, 0] - M[:, 1]
    est["mean_diff_z"] = dm.mean() / (dm.std(ddof=1) / np.sqrt(n))
    # pilot check on the per-dataset contrast d_i = W_i[steiner] - W_i[standard]
    d = W[:, 0] - W[:, 1]
    est["pilot_z"] = d.mean() / (d.std(ddof=1) / np.sqrt(n))
    est["sd_d_rel"] = d.std(ddof=1) / tot
    est["n_rep"] = n
    return est


def summarize(df):
    rng = np.random.default_rng(2026)
    rows = []
    for (aim, scen, block, V, m), d in df.groupby(["aim", "scenario", "block", "V", "m"]):
        W, M = per_rep(d)
        rows.append(dict(aim=aim, scenario=scen, block=block, V=V, m=m,
                         **summarize_cell(W, M, V, m, rng)))
    return pd.DataFrame(rows)


def edge_check(df):
    """Share of outer folds whose tuned setting sits at each end of its learner's grid (aim a)."""
    a = df[(df.aim == "a") & (df.scenario != "library")]
    rows = []
    for scen, d in a.groupby("scenario"):
        cols = TUNED[scen]
        ch = np.concatenate([np.array(c.split(","), int) for c in d.choice])
        rows.append(dict(scenario=scen, low_edge=np.mean(ch == cols[0]), high_edge=np.mean(ch == cols[-1]),
                         modal=int(pd.Series(ch).mode()[0]) - cols[0]))
    return pd.DataFrame(rows)


def agreement(df):
    """Mechanism check (aim a): share of pairs of outer folds that choose the same setting."""
    a = df[df.aim == "a"].copy()

    def pair_agree(c):
        x = np.array(c.split(","), int)
        same = (x[:, None] == x[None, :]).sum() - len(x)
        return same / (len(x) * (len(x) - 1))

    a["agree"] = a.choice.map(pair_agree)
    return a.groupby(["scenario", "V", "m", "kind"]).agree.mean().unstack("kind").reset_index()


def scen_order(aim):
    return {"a": list(TUNED), "b": list(TUNED), "c": list(FIXED)}[aim]


def fig_dots(s, col, path, xlabel, titles):
    """Dot plot of one contrast per aim, scenario and design, with 95% bootstrap intervals."""
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": "0.6", "xtick.color": "0.3",
                         "ytick.color": "0.15", "axes.labelcolor": "0.15"})
    fig, axes = plt.subplots(3, 1, figsize=(7, 8.6), gridspec_kw={"height_ratios": [4, 8, 4], "hspace": 0.28})
    for ax, aim in zip(axes, "abc"):
        sa = s[s.aim == aim]
        ylabels, y = [], 0
        blocks = ["reg"] if aim != "b" else ["ate1", "ate2"]
        for block in blocks:
            for scen in scen_order(aim):
                for k, des in enumerate(DESIGN_ORDER):
                    r = sa[(sa.scenario == scen) & (sa.block == block) & (sa.V == des[0]) & (sa.m == des[1])]
                    if r.empty:
                        continue
                    r = r.iloc[0]
                    yy = y + (k - 2) * 0.15
                    ax.errorbar(100 * r[col], yy,
                                xerr=[[100 * (r[col] - r[col + "_lo"])], [100 * (r[col + "_hi"] - r[col])]],
                                fmt=MARKERS[des], ms=4.5, color=COLORS[des], lw=1.0, mec="white", mew=0.6,
                                label=DESIGN_LABEL[des] if y == 0 else None)
                lab = scen if aim != "b" else f"{scen}, {BLOCK_LABEL[block]}"
                ylabels.append((y, lab))
                if y > 0:
                    ax.axhline(y - 0.5, color="0.9", lw=0.6, zorder=0)
                y += 1
        ax.axvspan(-5, 5, color="0.94", zorder=0, lw=0)
        ax.axvline(0, color="0.45", lw=0.8, zorder=1)
        ax.set_yticks([t for t, _ in ylabels])
        ax.set_yticklabels([l for _, l in ylabels])
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(y - 0.5, -0.5)
        ax.set_title(titles[aim], fontsize=9, loc="left")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, handletextpad=0.3)
    fig.supxlabel(xlabel, y=0.07, fontsize=8)
    fig.subplots_adjust(left=0.25, right=0.97, top=0.97, bottom=0.135)
    fig.savefig(path, dpi=200)
    plt.close(fig)


TITLES = {"a": "(a) error of a tuned learner",
          "b": "(b) cross-fit AIPW estimate of the ATE",
          "c": "(c) Bates et al. MSE estimate (one run)"}


def main():
    OUT.mkdir(exist_ok=True)
    df = load()
    s = summarize(df)
    s.to_csv(OUT / "summary.csv", index=False)
    e = edge_check(df)
    e.to_csv(OUT / "edge_check.csv", index=False)
    pd.set_option("display.width", 220)
    cols = ["aim", "scenario", "block", "V", "m", "n_rep", "excess", "excess_se", "split_share",
            "w_ratio", "w_ratio_se", "excess_R200", "equal_compute", "mean_diff_z", "pilot_z", "W_std", "B"]
    print(s[cols].round(3).to_string(index=False))
    print(e.round(3).to_string(index=False))
    g = agreement(df)
    g.to_csv(OUT / "agreement.csv", index=False)
    print(g.round(3).to_string(index=False))
    if "--figs" in sys.argv:
        fig_dots(s, "excess", OUT / "fig1_same_folds.png",
                 "change in variance, one aligned/Steiner run vs one standard run (%)\ngrey band: within 5%", TITLES)
        fig_dots(s, "equal_compute", OUT / "fig2_equal_compute.png",
                 "change in variance, c aligned/Steiner runs vs one standard run, equal compute (%)\ngrey band: within 5%", TITLES)


if __name__ == "__main__":
    main()
