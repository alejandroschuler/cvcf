"""The relative differences of the MSEs and of the CPU times of Steiner and rerandomized nested CV, as macros.

One macro per condition and aim for the MSEs and one per condition for the
CPU times, in percent, and the number of runs as a methods setting, counted
from the stored results.
"""
import pandas as pd

import artefacts as art
from simreport import runtime
from simreport.relmse import table

df = pd.concat(
    [pd.read_parquet(art.track_read(p)) for p in snakemake.input.results],  # noqa: F821
    ignore_index=True,
)
runs = df.groupby("design").rep.nunique()
assert runs.nunique() == 1, f"designs have different numbers of runs: {runs.to_dict()}"

t = table(df)
print(t.round(2).to_string(index=False))
tt = runtime.table(df)
print(tt.round(2).to_string(index=False))

COND = {"base": "Base", "steiner": "Steiner", "folds": "Folds", "large": "Large", "stable": "Stable", "repetition": "Repetition"}
AIM = {"err": "Err", "ate": "Ate", "cvmse": "Mse"}
# Adding 0.0 turns a negative zero after rounding into a positive one, so a
# cell such as -0.03 prints as 0.0 and not as -0.0.
macros = {
    f"resSim{COND[r.condition]}{AIM[r.aim]}": art.num(round(r.D, 1) + 0.0, 1)
    for r in t.itertuples()
}
# CPU time depends on the machine, so the times are rounded to whole percents.
macros |= {f"resSim{COND[r.condition]}Time": art.num(round(r.T) + 0.0, 0) for r in tt.itertuples()}
macros["mthSimRuns"] = art.int(runs.iloc[0])
art.emit_numbers(snakemake.output[0], **macros)  # noqa: F821
