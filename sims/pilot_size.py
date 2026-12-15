"""Size the full run from the pilot. For each cell, the contrast is the mean of
d_i = (W_i[steiner] - W_i[standard]) / total, the per-dataset excess split variance.
Two requirements (design-and-report-simulations, piloting.md):
  difference:  n >= (k sd(d) / |dbar|_lo)^2 with k = 3, sized on the lower bound |dbar| - 1.96 se
  equivalence: n >= (2 k sd(d) / Delta)^2 with k = 2 and margin Delta = 0.05 (5% of one-run variance)
"""
import numpy as np, pandas as pd
from analyze import load, per_rep, components
df = load()
rows = []
for (aim, scen, block, V, m), d in df.groupby(["aim", "scenario", "block", "V", "m"]):
    W, M = per_rep(d)
    w, B = components(W, M)
    tot = B + w[1]
    x = (W[:, 0] - W[:, 1]) / tot
    n = len(x); dbar, sd = x.mean(), x.std(ddof=1); z = dbar / (sd / np.sqrt(n))
    lo = max(0, abs(dbar) - 1.96 * sd / np.sqrt(n))
    rows.append(dict(aim=aim, scenario=scen, block=block, V=V, m=m, n_pilot=n, excess=dbar, z=z,
                     n_diff=np.inf if lo == 0 else int(np.ceil((3 * sd / lo) ** 2)),
                     n_equiv=int(np.ceil((2 * 2 * sd / 0.05) ** 2))))
r = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(r.round(3).to_string(index=False))
print("\nlargest equivalence requirement by block:", r.groupby("block").n_equiv.max().to_dict())
