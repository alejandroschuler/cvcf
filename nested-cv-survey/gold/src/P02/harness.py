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
from sklearn.ensemble import RandomForestRegressor
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "src"))
from blockreg import selection as m

count_fits(RandomForestRegressor)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 5)); y = np.sin(X[:, 0]) + X[:, 1] + rng.normal(scale=.5, size=n)
t = time.time()
res = m.nested_block_error(X, y, m.assign_blocks(n, K, seed=1))
print(res)
L = len(m.LEAF_GRID)
inner = tally(n * (K - 2) // K)["RandomForestRegressor"]
print("outer fits:", total("RandomForestRegressor") - inner, "time %.1fs" % (time.time() - t))
report("P02", K, L, L * K * (K - 1) // 2, inner)
