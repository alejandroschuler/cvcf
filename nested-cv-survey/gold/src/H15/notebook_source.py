# %%
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.model_selection import KFold
from sklearn.neighbors import KNeighborsRegressor

# %%
rng = np.random.default_rng(31)
n, p = 800, 6
X = rng.normal(size=(n + 400, p))
f = np.sin(X[:, 0]) + X[:, 1] * X[:, 2] + 0.5 * X[:, 3]
y = f + rng.normal(scale=0.5, size=n + 400)
X_train, y_train = X[:n], y[:n]
X_new, y_new = X[n:], y[n:]

# %%
base_models = {
    "ridge": RidgeCV(alphas=np.logspace(-2, 2, 9)),
    "forest": RandomForestRegressor(n_estimators=150, min_samples_leaf=3, random_state=0),
    "knn": KNeighborsRegressor(n_neighbors=15),
}

# %%
splitter = KFold(n_splits=5, shuffle=True, random_state=0)
oof = np.zeros((n, len(base_models)))
for train_idx, valid_idx in splitter.split(X_train):
    for col, model in enumerate(base_models.values()):
        fitted = model.fit(X_train[train_idx], y_train[train_idx])
        oof[valid_idx, col] = fitted.predict(X_train[valid_idx])

# %%
meta = LinearRegression(positive=True).fit(oof, y_train)
print(dict(zip(base_models, meta.coef_.round(3))))

# %%
full_preds = np.column_stack(
    [m.fit(X_train, y_train).predict(X_new) for m in base_models.values()]
)
stacked = meta.predict(full_preds)
print("stacked test MSE:", round(float(np.mean((y_new - stacked) ** 2)), 3))
