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
from sklearn.ensemble import GradientBoostingRegressor
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import boost_early_stop as m

count_fits(GradientBoostingRegressor)
n, K = 600, 6
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 6)); y = X[:, 0] * X[:, 1] + rng.normal(scale=.5, size=n)
t = time.time()
res = m.nested_boost_error(X, y, m.make_folds(n, K, seed=1))
print(res)
inner = tally(n * (K - 2) // K)["GradientBoostingRegressor"]
print("outer fits:", total("GradientBoostingRegressor") - inner, "time %.1fs" % (time.time() - t))
report("P15", K, 1, K // 2, inner)
