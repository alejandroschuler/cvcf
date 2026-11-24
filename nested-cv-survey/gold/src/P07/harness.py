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
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import compare_learners as m

classes = (Ridge, ExtraTreesRegressor, KernelRidge)
count_fits(*classes)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.uniform(-2, 2, size=(n, 4)); y = np.sin(2 * X[:, 0]) + X[:, 1] + rng.normal(scale=.3, size=n)
t = time.time()
res = m.compare_learners(X, y, m.make_folds(n, K, seed=1))
print(res)
L = len(m.CANDIDATES)
c = tally(n * (K - 2) // K)
print(dict(c), "time %.1fs" % (time.time() - t))
assert all(c[k.__name__] == K * (K - 1) // 2 for k in classes)
report("P07", K, L, L * K * (K - 1) // 2, sum(c.values()))
