import sys, pathlib
import numpy as np
from sklearn.linear_model import Lasso
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import lasso_nested_error as m

LOG = []
class CountingLasso(Lasso):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.Lasso = CountingLasso

rng = np.random.default_rng(1)
n, p, K, L = 600, 10, 5, 3
X = rng.normal(size=(n, p))
y = X[:, 0] - 0.5 * X[:, 1] + rng.normal(size=n)
errs, chosen = m.nested_mse(X, y, n_folds=K)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "mse", errs.mean().round(3))
expected = L * K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
