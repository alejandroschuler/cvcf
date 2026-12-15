"""Run any subset of the grid. Results go to results/<VERSION>/<block>/V<V>m<m>/rep<NNNNN>.parquet,
one file per dataset, so reruns skip finished cells and partial runs add rows.

    .venv/bin/python run.py --blocks reg --designs 5,2 7,3 --reps 0 200 --jobs 10
"""
import argparse
import os
import time
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

from cvsim.study import DESIGNS, VERSION, run_cell  # noqa: E402

ROOT = Path(__file__).parent / "results" / VERSION


def path_for(block, V, m, rep):
    return ROOT / block / f"V{V}m{m}" / f"rep{rep:05d}.parquet"


def do(block, V, m, rep):
    p = path_for(block, V, m, rep)
    if p.exists():
        return 0
    df = pd.DataFrame(run_cell(block, V, m, rep))
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    df.to_parquet(tmp)
    tmp.rename(p)  # atomic: a killed run leaves no half-written file
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", nargs="+", default=["reg", "ate1", "ate2"])
    ap.add_argument("--designs", nargs="+", default=[f"{V},{m}" for V, m in DESIGNS])
    ap.add_argument("--reps", nargs=2, type=int, default=[0, 2])
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    designs = [tuple(int(x) for x in d.split(",")) for d in a.designs]
    tasks = [(b, V, m, r) for b in a.blocks for (V, m) in designs for r in range(*a.reps)
             if not path_for(b, V, m, r).exists()]
    t0 = time.time()
    done = Parallel(n_jobs=a.jobs, verbose=0)(delayed(do)(*t) for t in tasks)
    print(f"{sum(done)} cells in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
