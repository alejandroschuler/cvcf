import sys, pathlib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "src"))
from effectkit import crossfit as m

LOG = []
class CountingRF(RandomForestRegressor):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.RandomForestRegressor = CountingRF

rng = np.random.default_rng(2)
n, K, L = 600, 5, 3
X = rng.normal(size=(n, 6))
treat = rng.binomial(1, 0.5, n).astype(float)
y = X[:, 0] + 0.8 * treat + rng.normal(size=n)
est, se = m.aipw_crossfit(X, treat, y, n_folds=K, seed=3)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "ate", round(est, 3), "se", round(se, 3))
expected = L * K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
