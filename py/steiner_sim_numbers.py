"""The relative difference of the MSEs of Steiner and rerandomized nested CV, as macros.

One macro per condition and aim, in percent, and the number of runs as a
methods setting, counted from the stored results.
"""
import pandas as pd

import artefacts as art
from simreport.relmse import table

df = pd.concat(
    [pd.read_parquet(art.track_read(p)) for p in snakemake.input.results],  # noqa: F821
    ignore_index=True,
)
runs = df.groupby("design").rep.nunique()
assert runs.nunique() == 1, f"designs have different numbers of runs: {runs.to_dict()}"

t = table(df)
print(t.round(2).to_string(index=False))

COND = {"base": "Base", "steiner": "Steiner", "large": "Large", "stable": "Stable", "compute": "Compute"}
AIM = {"err": "Err", "ate": "Ate", "cvmse": "Mse"}
# Adding 0.0 turns a negative zero after rounding into a positive one, so a
# cell such as -0.03 prints as 0.0 and not as -0.0.
macros = {
    f"resSim{COND[r.condition]}{AIM[r.aim]}": art.num(round(r.D, 1) + 0.0, 1)
    for r in t.itertuples()
}
macros["mthSimRuns"] = art.int(runs.iloc[0])
art.emit_numbers(snakemake.output[0], **macros)  # noqa: F821
