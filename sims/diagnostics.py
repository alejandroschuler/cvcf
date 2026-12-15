"""DGP diagnostics: variance explained, overlap, and each learner setting's true risk
at the inner and outer training sizes (averaged over training draws, on a large test draw)."""
import numpy as np, pandas as pd
from cvsim.study import (draw_reg, draw_ate, f_reg, expit, REG_UNION, PI_UNION, TUNED, OVERLAP)

rng = np.random.default_rng(12345)
Xb, yb = draw_reg(200_000, rng)
print(f"reg: Var f = {f_reg(Xb).var():.3f}, noise var = 1, R2 = {f_reg(Xb).var()/yb.var():.3f}")
for blk, ov in OVERLAP.items():
    X = rng.uniform(-1, 1, (200_000, 4)); pi = expit(ov * (X[:, 0] - 0.5 * X[:, 1]))
    print(f"{blk}: pi range [{pi.min():.3f}, {pi.max():.3f}], P(pi<0.05 or >0.95) = {np.mean((pi<.05)|(pi>.95)):.3f}, "
          f"E[1/pi] = {np.mean(1/pi):.2f}")

Xt, yt = draw_reg(20_000, rng)
rows = []
for ntr in [60, 80]:
    R = []
    for r in range(40):
        X, y = draw_reg(ntr, np.random.default_rng([99, ntr, r]))
        R.append(((REG_UNION.fit_predict(X, y, Xt) - yt[:, None]) ** 2).mean(0))
    R = np.array(R)
    for j, g in enumerate(REG_UNION.grid):
        rows.append(dict(ntr=ntr, setting=g, risk=R[:, j].mean(), sd=R[:, j].std()))
d = pd.DataFrame(rows).pivot(index="setting", columns="ntr", values=["risk", "sd"]).round(3)
print(d.loc[REG_UNION.grid].to_string())
