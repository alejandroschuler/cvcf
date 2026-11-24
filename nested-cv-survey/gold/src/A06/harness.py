import sys, pathlib
import numpy as np
from sklearn.linear_model import LogisticRegression
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import screening_error as m

LOG = []
class CountingLogit(LogisticRegression):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.LogisticRegression = CountingLogit

rng = np.random.default_rng(6)
n, K = 600, 5
X = rng.normal(size=(n, 8))
y = (X[:, 0] + rng.logistic(size=n) > 0).astype(int)
res = m.nested_error(X, y, n_chunks=K)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, res)
expected = K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
