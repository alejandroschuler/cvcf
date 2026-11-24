import sys, pathlib, time
import numpy as np
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import lpo_auc as m

rng = np.random.default_rng(15)
n = 200
y = (rng.uniform(size=n) < 0.3).astype(int)
X = rng.normal(size=(n, 6)) + 0.7 * y[:, None] * (np.arange(6) < 2)
t = time.time()
auc = m.leave_pair_out_auc(X, y, max_pairs=1500)
print("leave-pair-out AUC", round(auc, 3), "seconds", round(time.time() - t, 1))
assert 0.5 < auc < 1
print("ran without error PASS")
