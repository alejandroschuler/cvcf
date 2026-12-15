"""Simulate one design of the comparison of Steiner and rerandomized nested CV.

Writes one row per (run, scheme, split, learners) to the parquet file of the
design. Run by the rule simulate_steiner of the Snakefile.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import pandas as pd  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402

from sim.design import RUNS, run_runs  # noqa: E402

CHUNK = 200  # runs per task

design = snakemake.wildcards.design  # noqa: F821
frames = Parallel(n_jobs=snakemake.threads)(  # noqa: F821
    delayed(run_runs)(design, s, min(s + CHUNK, RUNS)) for s in range(0, RUNS, CHUNK)
)
df = pd.concat(frames, ignore_index=True)
assert df.rep.nunique() == RUNS
df.to_parquet(snakemake.output[0])  # noqa: F821
