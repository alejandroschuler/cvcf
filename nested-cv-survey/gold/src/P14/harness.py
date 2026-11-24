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
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "src"))
from hetfx import drlearn as m

count_fits(RandomForestRegressor, LogisticRegression)
n, K = 500, 5
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 5)); a = rng.binomial(1, 1 / (1 + np.exp(-X[:, 0]))).astype(float)
y = X[:, 0] + a * (1 + X[:, 1]) + rng.normal(size=n)
t = time.time()
with tempfile.TemporaryDirectory() as tmp:
    res = m.dr_learner(X, a, y, m.assign_chunks(n, K, seed=1), os.path.join(tmp, "c"))
print(res["ate"], res["se"])
c = tally(n * (K - 2) // K)
print(dict(c), "time %.1fs" % (time.time() - t))
assert c["RandomForestRegressor"] == c["LogisticRegression"] == K * (K - 1) // 2
report("P14", K, 1, K * (K - 1) // 2, c["RandomForestRegressor"])
