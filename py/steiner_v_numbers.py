"""Numbers and the table of all cells of the V sweep, from results/steiner-v/summary.csv.

Macros, all in percent of the variance of one run of rerandomized nested CV:
  \\wip<Scheme><Aim><Design><Channel>   Scheme St or Hy; Channel Total, Cross or Shared
  \\wip<Scheme><Aim><Design><Channel>Se its Monte Carlo SE
  \\wipDiff<Aim><Design><Channel>(Se)   Steiner minus hybrid, for m > 2
  \\wipShare<Aim><Design>               the split share of rerandomized nested CV
Design names spell out V and m, as in VfiveMtwo. Methods settings are read
from the simulation output. Run by the rule steiner_v_numbers of the Snakefile.
"""
import pandas as pd

import artefacts as art

WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 9: "nine", 10: "ten",
         12: "twelve", 13: "thirteen", 25: "twentyfive"}
AIM = {"a_full": "AFull", "a_ridge": "ARidge", "c_tree": "CTree", "c_ols": "COls"}
AIM_LABEL = {"a_full": "(a) ridge or tree", "a_ridge": "(a) ridge", "c_tree": "(c) depth-2 tree",
             "c_ols": "(c) OLS"}

s = pd.read_csv(art.track_read(snakemake.input.summary))  # noqa: F821
assert s.datasets.nunique() == 1 and s.splits.nunique() == 1 and s.n.nunique() == 1


def design(r):
    return f"V{WORDS[r.V]}M{WORDS[r.m]}"


def pm(x, digits=1):
    """A signed number for the table, in math mode; a value that rounds to zero prints as 0.0."""
    x = round(x, digits) + 0.0
    return f"${x:+.{digits}f}$".replace("+0.0$", "0.0$")


macros = {}
for r in s.itertuples():
    key = AIM[r.aim] + design(r)
    macros[f"wipShare{key}"] = art.num(r.split_share, 2)
    for tag, Tag in (("st", "St"), ("hy", "Hy")):
        if tag == "hy" and r.m == 2:
            continue
        for ch in ("total", "cross", "shared"):
            macros[f"wip{Tag}{key}{ch.title()}"] = art.num(round(getattr(r, f"{tag}_{ch}"), 1) + 0.0, 1)
            macros[f"wip{Tag}{key}{ch.title()}Se"] = art.num(getattr(r, f"{tag}_{ch}_se"), 1)
    if r.m > 2:
        for ch in ("total", "cross", "shared"):
            macros[f"wipDiff{key}{ch.title()}"] = art.num(round(getattr(r, f"diff_{ch}"), 1) + 0.0, 1)
            macros[f"wipDiff{key}{ch.title()}Se"] = art.num(getattr(r, f"diff_{ch}_se"), 1)

designs = s[["V", "m"]].drop_duplicates().sort_values(["m", "V"])
macros["mthSteinerVN"] = art.int(s.n.iloc[0])
macros["mthSteinerVDatasets"] = art.int(s.datasets.iloc[0])
macros["mthSteinerVSplits"] = art.int(s.splits.iloc[0])
macros["mthSteinerVAligned"] = art.numlist(designs[designs.m == 2].V.tolist())
macros["mthSteinerVSystems"] = art.words(
    [f"$S(2,{m},{V})$" for V, m in designs[designs.m > 2][["V", "m"]].itertuples(index=False)], escape=False)
macros["mthSteinerVDesigns"] = art.int(len(designs))
art.emit_numbers(snakemake.output.numbers, **macros)  # noqa: F821

# ---- the table of all cells
rows = []
for r in s.itertuples():
    hy = r.m > 2
    rows.append({
        "aim": AIM_LABEL[r.aim],
        "$V$": r.V, "$m$": r.m, "$V'$": r.Vp,
        "split share": f"{r.split_share:.2f}",
        "total": pm(r.st_total), "SE": f"{r.st_total_se:.1f}",
        "cross": pm(r.st_cross), "shared": pm(r.st_shared),
        "total ": pm(r.hy_total) if hy else "", "cross ": pm(r.hy_cross) if hy else "",
        "shared ": pm(r.hy_shared) if hy else "",
    })
t = pd.DataFrame(rows)
art.save_table(snakemake.output.table, t, escape=False, column_format="llrrrrrrrrrr",  # noqa: F821
               longtable=True)
