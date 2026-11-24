import sys, pathlib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / "plant" / "analysis"))
import plr_hgb_crossfit as m

MODELS = []
class RecordingHGB(HistGradientBoostingRegressor):
    def fit(self, X, y, *a, **k):
        super().fit(X, y, *a, **k)
        MODELS.append((self, len(X)))
        return self
m.HistGradientBoostingRegressor = RecordingHGB

# n is above 10,000 here on purpose: early_stopping="auto" switches on only then.
X, a, y = m.simulate(n=50_000)
theta, se = m.plr_crossfit(X, a, y, n_folds=5)
print("theta", round(theta, 3), "se", round(se, 3), "n", len(y), "models", len(MODELS))
assert len(MODELS) == 10
for model, n_train in MODELS:
    assert model.early_stopping == "auto" and n_train > 10_000
    assert hasattr(model, "validation_score_")
    assert model.n_iter_ < model.max_iter, (model.n_iter_, model.max_iter)
print("n_iter_:", [mod.n_iter_ for mod, _ in MODELS])
print("default holdout active in all 10 fits PASS")
