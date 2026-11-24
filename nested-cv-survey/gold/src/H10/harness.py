import sys, pathlib, tempfile
import numpy as np
from sklearn.linear_model import LassoCV
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "src"))
from nuisance import store as m

LOG = []
class CountingLassoCV(LassoCV):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.LassoCV = CountingLassoCV

rng = np.random.default_rng(17)
n, K = 600, 5
X = rng.normal(size=(n, 10))
a = X[:, 0] + rng.normal(size=n)
y = 0.5 * a + X[:, 1] + rng.normal(size=n)
folds = rng.permutation(n) % K
out = tempfile.mkdtemp()
m.fit_and_save(X, a, y, folds, out)
after_fit = len(LOG)
theta, se = m.load_and_estimate(X, a, y, folds, out)
print("LassoCV fits", after_fit, "after estimation", len(LOG), "theta", round(theta, 3), "se", round(se, 3))
assert after_fit == 2 * K and len(LOG) == 2 * K
print("outer fits 2K =", 2 * K, "PASS (no refit when reloading)")
