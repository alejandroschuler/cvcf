import sys, pathlib
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import crossfit_ate_boost as m

LOG = []
class CountingGB(GradientBoostingRegressor):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
m.GradientBoostingRegressor = CountingGB

rng = np.random.default_rng(8)
n, K = 600, 5
X = rng.normal(size=(n, 5))
a = rng.binomial(1, 1 / (1 + np.exp(-X[:, 0]))).astype(float)
y = X[:, 1] + 1.0 * a + rng.normal(size=n)
est, se = m.crossfit_ate(X, a, y, n_folds=K)
print("fits", len(LOG), "sizes", sorted(set(LOG)), "ate", round(est, 3), "se", round(se, 3))
assert len(LOG) == K, (len(LOG), K)
print("observed", len(LOG), "expected", K, "PASS")
