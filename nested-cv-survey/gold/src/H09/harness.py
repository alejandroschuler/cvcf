import sys, pathlib
import numpy as np
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import forest_size_selection as m

rng = np.random.default_rng(16)
n = 600
X = rng.normal(size=(n, 8))
y = (X[:, 0] + rng.normal(size=n) > 0).astype(int)
size, curve = m.choose_forest_size(X, y)
print("chosen", size, "curve", curve.round(4))
assert size in m.SIZES and len(curve) == len(m.SIZES)
print("ran without error PASS")
