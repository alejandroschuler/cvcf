import sys, pathlib
import numpy as np
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import bic_lasso_oof as m

rng = np.random.default_rng(18)
n, p = 400, 30
X = rng.normal(size=(n, p))
y = X[:, 0] + 0.5 * X[:, 1] + rng.normal(size=n)
pred, sel = m.oof_predictions(X, y, n_folds=5)
r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
print("oof R2", round(r2, 3), "selected", sel)
assert len(sel) == 5 and np.isfinite(pred).all()
print("ran without error PASS")
