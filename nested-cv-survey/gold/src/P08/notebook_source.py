# %%
import sys
sys.path.insert(0, "../src")

import numpy as np
from uplift.dr_parts import assign_parts, dr_learner

# %%
rng = np.random.default_rng(10)
n, p = 600, 6
X = rng.normal(size=(n, p))
a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * X[:, 0]))).astype(float)
tau = 1.0 + X[:, 1]
y = X[:, 0] + a * tau + rng.normal(size=n)

# %%
part_id = assign_parts(n, 5, seed=4)
fit = dr_learner(X, a, y, part_id)
print("ATE %.3f (se %.3f)" % (fit["ate"], fit["se"]))
print("corr with true effect: %.3f" % np.corrcoef(fit["tau_hat"], tau)[0, 1])
