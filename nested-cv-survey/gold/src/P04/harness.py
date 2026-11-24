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
from sklearn.linear_model import Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import stacked_error as m

classes = (Ridge, KNeighborsRegressor, DecisionTreeRegressor)
count_fits(*classes)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 6)); y = np.sin(X[:, 0]) + X[:, 1] ** 2 + rng.normal(scale=.5, size=n)
t = time.time()
res = m.nested_stack_error(X, y, m.assign_chunks(n, K, seed=1))
print(res["test_error"])
M = len(m.BASE)
c = tally(n * (K - 2) // K)
inner = sum(c.values())
print(dict(c), "time %.1fs" % (time.time() - t))
assert all(c[k.__name__] == K * (K - 1) // 2 for k in classes)
report("P04", K, M, M * K * (K - 1) // 2, inner)
