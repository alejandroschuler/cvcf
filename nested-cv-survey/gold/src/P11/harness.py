import sys, os, time, json, collections
import numpy as np

RECORDS = []


def count_fits(*classes):
    for cls in classes:
        orig = cls.fit

        def fit(self, X, y, *a, _orig=orig, _name=cls.__name__, **k):
            RECORDS.append((_name, len(X)))
            return _orig(self, X, y, *a, **k)
        cls.fit = fit


def tally(n_inner_rows):
    out = collections.Counter()
    for name, rows in RECORDS:
        if rows == n_inner_rows:
            out[name] += 1
    return out


def total(name):
    return sum(1 for r in RECORDS if r[0] == name)


def report(item, K, L, expected, observed):
    ok = observed == expected
    print(f"{item}: K={K} L={L} expected_inner_fits={expected} observed_inner_fits={observed} passed={ok}")
    assert ok
import tempfile
from sklearn.linear_model import ElasticNet
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import enet_select as m

count_fits(ElasticNet)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 10)); y = X[:, 0] - X[:, 1] + rng.normal(size=n)
t = time.time()
grid = (0.2, 0.5, 0.9)
with tempfile.TemporaryDirectory() as tmp:
    res = m.nested_enet(X, y, m.make_folds(n, K, seed=1), tmp, l1_ratios=grid)
print(res)
inner = tally(n * (K - 2) // K)["ElasticNet"]
print("outer fits:", total("ElasticNet") - inner, "time %.1fs" % (time.time() - t))
report("P11", K, len(grid), len(grid) * K * (K - 1) // 2, inner)
