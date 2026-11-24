# %%
import sys
sys.path.insert(0, "../src")

import numpy as np
from polval.blockfit import assign_blocks, policy_value

# %%
rng = np.random.default_rng(21)
n, p = 600, 5
X = rng.normal(size=(n, p))
a = rng.binomial(1, 0.5, n).astype(float)
y = X[:, 0] + a * (0.8 * X[:, 1] - 0.2) + rng.normal(size=n)
e = np.full(n, 0.5)

# %%
rule = lambda Xb: Xb[:, 1] > 0.25
block_id = assign_blocks(n, 5, seed=2)
out = policy_value(X, a, y, block_id, rule, e, cache_dir=".cache/outcome_fits")
print("policy value %.3f (se %.3f)" % (out["value"], out["se"]))
print("ridge penalties:", out["alphas"])
