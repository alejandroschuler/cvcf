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
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "plant", "analysis"))
import fano_selection as m

count_fits(Ridge)
n, K = 700, 7
rng = np.random.default_rng(0)
X = rng.normal(size=(n, 8)); y = X[:, 0] + rng.normal(size=n)
t = time.time()
alphas = (0.1, 10.0, 1000.0)
res = m.nested_fano(X, y, m.make_folds(n, seed=1), alphas=alphas)
print(res)
inner = tally(n * 4 // K)["Ridge"]
print("outer fits:", total("Ridge") - inner, "time %.1fs" % (time.time() - t))
report("P16", K, len(alphas), K * len(alphas), inner)
