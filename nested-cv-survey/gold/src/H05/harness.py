import sys, pathlib
import numpy as np
from sklearn.tree import DecisionTreeClassifier
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import tree_depth_nested as m

LOG = []
class CountingTree(DecisionTreeClassifier):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.DecisionTreeClassifier = CountingTree

rng = np.random.default_rng(14)
n, K, L = 600, 5, 3
X = rng.normal(size=(n, 6))
y = (X[:, 0] * X[:, 1] + rng.normal(scale=0.8, size=n) > 0).astype(int)
acc, depths = m.nested_accuracy(X, y, n_folds=K)
inner_size = n * (K - 1) // K * (K - 2) // (K - 1)
inner = sum(1 for s in LOG if s == inner_size)
print("total fits", len(LOG), "inner fits", inner, "acc", acc.round(3))
expected = L * K * (K - 1)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
