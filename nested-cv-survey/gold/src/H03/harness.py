import sys, pathlib, os, tempfile
import numpy as np
from sklearn.linear_model import ElasticNet
here = pathlib.Path(__file__).parent
os.chdir(tempfile.mkdtemp())          # fresh joblib cache directory
sys.path.insert(0, str(here / "plant" / "analysis"))
import enet_memoized as m

LOG = []
class CountingEN(ElasticNet):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.ElasticNet = CountingEN

rng = np.random.default_rng(13)
n, K, L = 600, 5, 3
X = rng.normal(size=(n, 15))
y = X[:, 0] - X[:, 1] + rng.normal(size=n)
err = m.test_errors(X, y, n_folds=K)
inner_size = n * (K - 1) // K * (K - 2) // (K - 1)
inner = sum(1 for s in LOG if s == inner_size)
print("total executed fits", len(LOG), "inner fits", inner)
expected = L * K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
