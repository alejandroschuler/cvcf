"""Write every artefact of the notes document paper/notes/2026-12-03-aligned-cv-simulation.tex
into paper/notes/artefacts/: the figures, the tables, and one numbers file of macros, so the
note types no number from code or config. Results macros start with \\wip, settings with \\mth.

    .venv/bin/python emit_note.py

The project now has the artefacts pipeline (.artefacts.toml, Snakefile), but this script
is not yet a Snakemake rule, so its outputs carry no stamps. It follows the pipeline's
layout and naming, so moving it onto the emit helpers needs no change to the note.
The do-not-edit README in notes/artefacts/ comes from the pipeline setup.
"""
import datetime
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

import analyze as an
from cvsim import study as st
from cvsim.learners import KNN, Library, Ridge, Tree

HERE = Path(__file__).parent
NOTES = HERE.parent / "paper" / "notes" / "artefacts"
STEM = "aligned-cv"
PILOT = 200     # datasets per cell in the pilot that sized the full run (results/v3 reps 0-199)
DIAG_ROWS = 80  # training rows for the true-risk diagnostic: the outer training size of aligned V = 5
MACROS = {}


def mac(name, value):
    assert name.isalpha() and name not in MACROS, name
    MACROS[name] = value


def num(x, d=1, sign=False):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return f"\\ensuremath{{{s}}}"


def pct(x, d=1, sign=True):
    return num(100 * x, d, sign) + "\\%"


def pct_ci(r, col="excess"):
    return f"{pct(r[col])} ({pct(r[col + '_lo'])} to {pct(r[col + '_hi'])})"


def cell(s, aim, scen, V, m, block="reg"):
    return s[(s.aim == aim) & (s.scenario == scen) & (s.V == V) & (s.m == m) & (s.block == block)].iloc[0]


def diagnostics():
    """Variance explained, overlap, and true risks of the library's three learners at the
    outer training size of the base design (80 rows), as in diagnostics.py."""
    rng = np.random.default_rng(12345)
    Xb, yb = st.draw_reg(200_000, rng)
    out = {"varf": st.f_reg(Xb).var(), "rsq": st.f_reg(Xb).var() / yb.var()}
    for blk, ov in st.OVERLAP.items():
        X = rng.uniform(-1, 1, (200_000, st.P_ATE))
        pi = st.expit(ov * (X[:, 0] - st.PI_X2 * X[:, 1]))
        out[blk] = (pi.min(), pi.max())
    Xt, yt = st.draw_reg(20_000, rng)
    lib = Library([Ridge([1.0]), Tree([2]), KNN([8])])
    R = np.array([((lib.fit_predict(*st.draw_reg(DIAG_ROWS, np.random.default_rng([99, DIAG_ROWS, r])), Xt)
                    - yt[:, None]) ** 2).mean(0) for r in range(40)])
    out["risk"] = R.mean(0)
    return out


def settings():
    mac("mthNreg", str(st.N0["reg"]))
    mac("mthDiagRows", str(DIAG_ROWS))
    mac("mthPilot", str(PILOT))
    mac("mthNate", str(st.N0["ate1"]))
    mac("mthSplits", str(st.S_SPLITS))
    mac("mthBoot", str(an.N_BOOT))
    mac("mthPreg", str(st.P_REG))
    mac("mthPate", str(st.P_ATE))
    mac("mthCoefLin", f"{st.COEF[0]:g}")
    mac("mthCoefSin", f"{st.COEF[1]:g}")
    mac("mthCoefStep", f"{st.COEF[2]:g}")
    mac("mthPiXtwo", f"{st.PI_X2:g}")
    mac("mthOverlapMod", f"{st.OVERLAP['ate1']:g}")
    mac("mthOverlapPoor", f"{st.OVERLAP['ate2']:g}")
    mac("mthTrunc", f"{st.PI_TRUNC:g}")
    mac("mthTruncHi", f"{1 - st.PI_TRUNC:g}")
    al = [V for V, m in st.DESIGNS if m == 2]
    stn = [(V, m) for V, m in st.DESIGNS if m > 2]
    mac("mthAlignedVs", ", ".join(f"${V}$" for V in al[:-1]) + f" and ${al[-1]}$")
    mac("mthSteinerDesigns", " and ".join(f"$V = {V}, m = {m}$" for V, m in stn))
    costs = {d: an.cost(*d, "standard") / an.cost(*d, "steiner") for d in st.DESIGNS}
    mac("mthCostMin", f"{min(costs.values()):.1f}")
    mac("mthCostMax", f"{max(costs.values()):.1f}")
    mac("mthCostList", ", ".join(f"{c:.2f}".rstrip("0").rstrip(".") + f" for $V = {V}" + (f", m = {m}$" if m > 2 else "$")
                                 for (V, m), c in costs.items()))


def results(s, ag, ed, dg):
    a, b, c = (s[s.aim == x] for x in "abc")
    sub = lambda d, **kw: d[np.logical_and.reduce([d[k].isin(v if isinstance(v, list) else [v]) for k, v in kw.items()])]
    mac("wipCells", str(len(s)))
    mac("wipCellsB", str(len(b)))
    mac("wipRepsReg", str(int(s[s.block == "reg"].n_rep.min())))
    mac("wipRepsAte", str(int(s[s.block != "reg"].n_rep.min())))
    mac("wipWithin", str(int((s.excess.abs() < 0.05).sum())))
    mac("wipMaxA", pct(a.excess.max()))
    mac("wipMaxC", pct(c.excess.max()))
    mac("wipMinB", pct(b.excess.min()))
    mac("wipMaxB", pct(b.excess.max()))
    mac("wipMaxAbsB", pct(b.excess.abs().max(), sign=False))
    mac("wipEqLeast", pct(-s.equal_compute.max(), 0, sign=False))
    mac("wipEqMost", pct(-s.equal_compute.min(), 0, sign=False))
    mac("wipEqLo", pct(s.equal_compute.min()))
    mac("wipEqHi", pct(s.equal_compute.max()))
    mac("wipEqUpperMax", pct(s.equal_compute_hi.max()))
    mac("wipMaxAll", pct(s.excess.max(), 0, sign=False))
    mac("wipMaxAllSD", pct(np.sqrt(1 + s.excess.max()) - 1, 0, sign=False))
    # the check of the proposition
    z = s.mean_diff_z.abs()
    mac("wipMaxZ", num(z.max()))
    mac("wipNz", str(int((z > 1.96).sum())))
    mac("wipNzExpected", f"{0.05 * len(s):.0f}")
    # aim (a)
    mac("wipARidgeLo", pct(sub(a, scenario="ridge").excess.min()))
    mac("wipARidgeHi", pct(sub(a, scenario="ridge").excess.max()))
    mac("wipAKnnLo", pct(sub(a, scenario="knn").excess.min()))
    mac("wipAKnnHi", pct(sub(a, scenario="knn").excess.max()))
    mac("wipALibLo", pct(sub(a, scenario="library").excess.min()))
    mac("wipALibHi", pct(sub(a, scenario="library").excess.max()))
    mac("wipATreeVfive", pct_ci(cell(s, "a", "tree", 5, 2)))
    mac("wipATreeVthree", pct_ci(cell(s, "a", "tree", 3, 2)))
    mac("wipATreeVnine", pct(cell(s, "a", "tree", 10, 2).excess))
    mac("wipAStableMaxAbs", pct(sub(a, scenario=["ridge", "knn"]).excess.abs().max(), sign=False))
    mac("wipAWorstSD", pct(np.sqrt(1 + a.excess.max()) - 1))
    mac("wipAMedRatio", pct(a.w_ratio.median() - 1, 0, sign=False))
    mac("wipAShareLo", pct(a.split_share.min(), 0, sign=False))
    mac("wipAShareHi", pct(a.split_share.max(), 0, sign=False))
    d = ag.steiner - ag.standard
    mac("wipAgreeMean", num(100 * d.mean()))
    mac("wipAgreeMax", num(100 * d.max(), 0))
    # aim (b)
    mac("wipBModLo", pct(sub(b, block="ate1").excess.min()))
    mac("wipBModHi", pct(sub(b, block="ate1").excess.max()))
    mac("wipBPoorLo", pct(sub(b, block="ate2").excess.min()))
    mac("wipBPoorHi", pct(sub(b, block="ate2").excess.max()))
    mac("wipBNabove", str(int((b.excess_lo > 0).sum())))
    mac("wipBNbelow", str(int((b.excess_hi < 0).sum())))
    mac("wipBRidgeLo", pct(sub(b, scenario="ridge").excess.min()))
    mac("wipBRidgeHi", pct(sub(b, scenario="ridge").excess.max()))
    mac("wipBTreePoorMax", pct(sub(b, scenario="tree", block="ate2").excess.max()))
    mac("wipBTreeModLo", pct(sub(b, scenario="tree", block="ate1").excess.min()))
    mac("wipBTreeModHi", pct(sub(b, scenario="tree", block="ate1").excess.max()))
    mac("wipBHalfWidth", pct(1.96 * b.excess_se.max(), 0, sign=False))
    # aim (c)
    mac("wipCShareMin", num(c.split_share.min(), 2))
    mac("wipCLo", pct(c.excess.min()))
    mac("wipCHi", pct(c.excess.max()))
    mac("wipCOlsVthree", pct_ci(cell(s, "c", "ols", 3, 2)))
    mac("wipCTreeSevenThree", pct_ci(cell(s, "c", "tree(depth=2)", 7, 3)))
    mac("wipCTreeVfive", pct_ci(cell(s, "c", "tree(depth=2)", 5, 2)))
    mac("wipCMaxVten", pct(c[c.V == 10].excess.max()))
    mac("wipCTreeThirteen", pct(cell(s, "c", "tree(depth=2)", 13, 4).excess))
    mac("wipCTreeFive", pct(cell(s, "c", "tree(depth=2)", 5, 2).excess))
    mac("wipCRLo", pct(c.excess_R200.min()))
    mac("wipCRHi", pct(c.excess_R200.max()))
    mac("wipCRatioMax", pct(c.w_ratio.max() - 1))
    # learner checks
    e = ed.set_index("scenario")
    mac("wipEdgeTree", pct(e.loc["tree", "low_edge"], 0, sign=False))
    mac("wipEdgeRidge", pct(e.loc["ridge", "low_edge"], 0, sign=False))
    mac("wipEdgeKnn", pct(max(e.loc["knn", ["low_edge", "high_edge"]]) + 0.005, 0, sign=False))
    # diagnostics
    mac("wipVarF", num(dg["varf"], 2))
    mac("wipRsq", num(dg["rsq"], 2))
    mac("wipRiskRidge", num(dg["risk"][0], 2))
    mac("wipRiskTree", num(dg["risk"][1], 2))
    mac("wipRiskKnn", num(dg["risk"][2], 2))
    mac("wipPiModLo", num(dg["ate1"][0], 2))
    mac("wipPiModHi", num(dg["ate1"][1], 2))
    mac("wipPiPoorLo", num(dg["ate2"][0], 2))
    mac("wipPiPoorHi", num(dg["ate2"][1], 2))


def learners_table(path):
    """Methods table: the grids, read from study.py."""
    g = lambda xs: ", ".join(xs)
    rows = [
        ("ridge", f"ridge regression on main terms, {len(st.RIDGE_L)} penalties from $10^{{{np.log10(st.RIDGE_L[0]):.0f}}}$ "
                  f"to $10^{{{np.log10(st.RIDGE_L[-1]):.0f}}}$, evenly spaced on the log scale; "
                  f"propensity: logistic regression with $C \\in \\{{10^{{{np.log10(st.LOGIT_C[0]):.0f}}}, \\dots, "
                  f"10^{{{np.log10(st.LOGIT_C[-1]):.0f}}}\\}}$",
         f"OLS (penalty $10^{{{np.log10(st.RIDGE_L[0]):.0f}}}$)", "stable fits, flat risk curve"),
        ("$k$-NN", f"$k \\in \\{{{g(map(str, st.KNN_K))}\\}}$; propensity: $k \\in \\{{{g(map(str, st.PI_KNN_K))}\\}}$",
         "$k = 8$", "unstable but local fits"),
        ("tree", f"one CART tree grown fully and cut at depth {g(str(d) for d in st.TREE_D if d)} or kept full; "
                 f"propensity: depth {g(map(str, st.PI_TREE_D))}",
         "depth 2, and full depth", "fits whose structure changes with a few rows"),
        ("library", "discrete selection among ridge (penalty 1), 8-NN and a depth-2 tree; "
                    "propensity: logistic ($C = 1$), 16-NN and a depth-2 tree", "",
         "near-tie between learners that predict differently"),
    ]
    lines = ["% Generated by sims/emit_note.py from cvsim/study.py. Do not edit.",
             "\\begin{tabular}{@{}p{0.11\\textwidth}p{0.47\\textwidth}p{0.15\\textwidth}p{0.19\\textwidth}@{}}",
             "\\toprule", "scenario & settings, aims (a) and (b) & fixed setting, aim (c) & why \\\\", "\\midrule"]
    lines += [" & ".join(r) + " \\\\" for r in rows]
    lines += ["\\bottomrule", "\\end{tabular}"]
    path.write_text("\n".join(lines) + "\n")


def cells_table(s, path):
    """Appendix table: every cell, as a longtable."""
    lab = {"reg": "", "ate1": "mod.", "ate2": "poor"}
    t = s.sort_values(["aim", "block", "scenario", "m", "V"])
    scen = lambda x: x.replace("knn", "$k$-NN").replace("(k=8)", " ($k = 8$)").replace("tree(depth=2)", "tree, depth 2").replace("tree(full)", "tree, full").replace("ols", "OLS")
    f = lambda x, d=1: f"${100 * x:+.{d}f}$"
    lines = ["% Generated by sims/emit_note.py from sims/record. Do not edit.",
             "\\begin{longtable}{@{}lllrrrrrrrr@{}}",
             "\\toprule",
             "aim & scenario & overlap & $V$ & $m$ & datasets & split share & split ratio & one run (\\%) & 95\\% interval & equal compute (\\%) \\\\",
             "\\midrule", "\\endhead"]
    prev = None
    for _, r in t.iterrows():
        if prev is not None and r.aim != prev:
            lines.append("\\midrule")
        prev = r.aim
        lines.append(" & ".join([f"{{({r.aim})}}", scen(r.scenario), lab[r.block], str(r.V), str(r.m), str(int(r.n_rep)),
                                 f"{r.split_share:.2f}", f"{r.w_ratio:.2f}", f(r.excess),
                                 f"${100 * r.excess_lo:+.1f}, {100 * r.excess_hi:+.1f}$", f(r.equal_compute)]) + " \\\\")
    lines += ["\\bottomrule", "\\end{longtable}"]
    path.write_text("\n".join(lines) + "\n")


def main():
    for d in ("figures", "tables", "numbers"):
        (NOTES / d).mkdir(parents=True, exist_ok=True)
    df = an.load()
    s = an.summarize(df)
    ag, ed = an.agreement(df), an.edge_check(df)
    an.fig_dots(s, "excess", NOTES / "figures" / f"{STEM}-same-folds.pdf",
                "change in variance, one aligned/Steiner run vs one standard run (%)\ngrey band: within 5%", an.TITLES)
    an.fig_dots(s, "equal_compute", NOTES / "figures" / f"{STEM}-equal-compute.pdf",
                "change in variance, c aligned/Steiner runs vs one standard run, equal compute (%)\ngrey band: within 5%",
                an.TITLES)
    learners_table(NOTES / "tables" / f"{STEM}-learners.tex")
    cells_table(s, NOTES / "tables" / f"{STEM}-cells.tex")
    settings()
    results(s, ag, ed, diagnostics())
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "sims"], cwd=HERE.parent, capture_output=True, text=True).stdout.strip()
    head = [f"% Generated by sims/emit_note.py on {datetime.date.today()} from results version {st.VERSION}",
            f"% (code commit {commit}{', uncommitted changes' if dirty else ''}). Do not edit; rerun the script."]
    body = [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in MACROS.items()]
    (NOTES / "numbers" / f"{STEM}.tex").write_text("\n".join(head + body) + "\n")
    print(f"{len(MACROS)} macros, 2 figures, 2 tables in {NOTES}")


if __name__ == "__main__":
    main()
