"""Summarize the V sweep: the excess variance of each scheme over rerandomized CV, by design, aim and channel.

Writes results/steiner-v/summary.csv, which the numbers, table and figure
rules read. Run by the rule steiner_v_summary of the Snakefile.
"""
import pandas as pd

import artefacts as art
from steinervreport.summary import summarize

frames = [summarize(pd.read_parquet(art.track_read(p))) for p in snakemake.input.results]  # noqa: F821
out = pd.concat(frames, ignore_index=True).sort_values(["aim", "Vp", "V"], kind="stable")
pd.set_option("display.width", 250)
print(out[["V", "m", "Vp", "aim", "split_share", "st_total", "st_total_se", "st_cross", "st_shared",
           "hy_total", "hy_cross", "hy_shared"]].round(2).to_string(index=False))
out.to_csv(snakemake.output[0], index=False)  # noqa: F821
