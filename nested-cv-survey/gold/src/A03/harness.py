import sys, pathlib
import numpy as np
from sklearn.svm import SVR
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import svr_blocks as m

LOG = []
class CountingSVR(SVR):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.SVR = CountingSVR

rng = np.random.default_rng(3)
n, K, L = 600, 5, 3
X = rng.uniform(-3, 3, size=(n, 4))
y = np.sin(X[:, 0]) + rng.normal(scale=0.4, size=n)
mse, picked = m.error_by_block(X, y, n_blocks=K)
inner_size = n * (K - 2) // K
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "mse", mse.mean().round(3))
expected = L * K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
