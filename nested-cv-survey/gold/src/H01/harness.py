import sys, pathlib
import numpy as np
from sklearn.linear_model import Ridge
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import ridge_pair_table as m

LOG = []
class CountingRidge(Ridge):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.Ridge = CountingRidge

rng = np.random.default_rng(9)
n, K, L = 600, 5, 3
X = rng.normal(size=(n, 20))
y = X[:, 0] + rng.normal(size=n)
cache = {}
err = m.nested_ridge_error(X, y, n_folds=K, cache=cache)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "cache entries", len(cache))
expected = L * K * (K - 1)
assert inner == expected and len(cache) == expected, (inner, len(cache))
print("observed", inner, "expected", expected, "PASS")
