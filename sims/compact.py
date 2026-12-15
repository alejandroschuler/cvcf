"""Combine the per-dataset result files of results/<VERSION> into one file per block and
design in record/<VERSION>/, which is the record kept in git. analyze.py reads either."""
from pathlib import Path
import pandas as pd
from cvsim.study import VERSION
src, dst = Path("results") / VERSION, Path("record") / VERSION
for d in sorted(src.glob("*/*")):
    df = pd.concat([pd.read_parquet(f) for f in sorted(d.glob("*.parquet"))], ignore_index=True)
    out = dst / f"{d.parent.name}_{d.name}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, compression="zstd")
    print(out, len(df))
