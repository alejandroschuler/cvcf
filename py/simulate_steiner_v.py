"""Run one fold design of the V sweep: Steiner, rerandomized and hybrid nested CV on shared outer partitions.

Writes one row per (dataset, split, aim), with the per-fold estimates of each
scheme. Run by the rule simulate_steiner_v of the Snakefile; the design
wildcard is V<V>m<m>, such as V13m4.
"""
import os
import re

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import pandas as pd  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402

from steinerv.channels import run_reps  # noqa: E402

N = 200          # rows, as in the base case of the Steiner simulation (sim.design)
DATASETS = 12_000
SPLITS = 2       # outer partitions per dataset; the second centers the cross channel of aim (a)
CHUNK = 100      # datasets per task

V, m = (int(x) for x in re.fullmatch(r"V(\d+)m(\d+)", snakemake.wildcards.design).groups())  # noqa: F821
frames = Parallel(n_jobs=snakemake.threads)(  # noqa: F821
    delayed(run_reps)(N, V, m, s, min(s + CHUNK, DATASETS), SPLITS) for s in range(0, DATASETS, CHUNK)
)
df = pd.concat(frames, ignore_index=True)
assert df.rep.nunique() == DATASETS and df.split.nunique() == SPLITS
df.to_parquet(snakemake.output[0])  # noqa: F821
