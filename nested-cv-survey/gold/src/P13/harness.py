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
from sklearn.neighbors import KNeighborsRegressor
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import knn_nested_variance as m

count_fits(KNeighborsRegressor)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 4)); y = np.cos(X[:, 0]) + X[:, 1] + rng.normal(scale=.4, size=n)
t = time.time()
ks = (3, 10, 30)
with tempfile.TemporaryDirectory() as tmp:
    res = m.nested_error_ci(X, y, m.make_folds(n, K, seed=1), os.path.join(tmp, "c"), ks=ks)
    print(res, "files:", len(os.listdir(os.path.join(tmp, "c"))))
inner = tally(n * (K - 2) // K)["KNeighborsRegressor"]
print("outer fits:", total("KNeighborsRegressor") - inner, "time %.1fs" % (time.time() - t))
report("P13", K, len(ks), len(ks) * K * (K - 1) // 2, inner)
