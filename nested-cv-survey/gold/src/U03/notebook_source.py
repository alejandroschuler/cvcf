# %%
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score

# %%
X, y = make_classification(
    n_samples=600, n_features=15, n_informative=5, flip_y=0.1, random_state=4
)

# %%
n_outer, n_inner = 5, 4
depth_grid = {"max_depth": [2, 5, None]}

outer_split = KFold(n_splits=n_outer, shuffle=True, random_state=1)
inner_split = KFold(n_splits=n_inner, shuffle=True, random_state=2)

# %%
tuned_forest = GridSearchCV(
    RandomForestClassifier(n_estimators=60, random_state=0),
    param_grid=depth_grid,
    cv=inner_split,
    scoring="roc_auc",
)
auc_by_block = cross_val_score(tuned_forest, X, y, cv=outer_split, scoring="roc_auc")

# %%
print("AUC per outer block:", np.round(auc_by_block, 3))
print("mean AUC: %.3f" % auc_by_block.mean())
