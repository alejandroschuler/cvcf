import sys, pathlib
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import boosting_ring_stop as m

LOG = []
class CountingGB(GradientBoostingRegressor):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.GradientBoostingRegressor = CountingGB

rng = np.random.default_rng(4)
n, K = 600, 6
X = rng.normal(size=(n, 5))
y = X[:, 0] * X[:, 1] + rng.normal(scale=0.7, size=n)
err, stages = m.boosted_test_error(X, y, n_folds=K)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "stages", stages)
assert inner == K, (inner, K)
print("observed", inner, "expected", K, "PASS")
