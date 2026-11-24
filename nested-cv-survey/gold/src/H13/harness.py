import sys, pathlib
import numpy as np
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import extratrees_explained_variance as m

rng = np.random.default_rng(19)
n = 400
X = rng.normal(size=(n, 6))
y = X[:, 0] + rng.normal(size=n)
r2, best = m.explained_variance(X, y, n_folds=5)
print("r2", round(r2, 3), best)
assert best.keys() == m.GRID.keys()
print("ran without error PASS")
