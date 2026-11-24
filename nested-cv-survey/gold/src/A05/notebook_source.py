# %%
import numpy as np
from sklearn.neighbors import KNeighborsRegressor

# %%
rng = np.random.default_rng(21)
n = 600
X = rng.uniform(-1, 1, size=(n, 3))
y = np.sin(3 * X[:, 0]) + X[:, 1] * X[:, 2] + rng.normal(scale=0.3, size=n)

# %%
K = 5
neighbors_grid = [2, 6, 18]
fold = rng.permutation(n) % K

# %%
test_mse = []
chosen_k = []
for v in range(K):
    train = np.flatnonzero(fold != v)
    test = np.flatnonzero(fold == v)
    others = [j for j in range(K) if j != v]
    inner_sets = [others[i:i + 2] for i in range(0, len(others), 2)]
    inner_err = np.zeros(len(neighbors_grid))
    for held in inner_sets:
        val = np.flatnonzero(np.isin(fold, held))
        fit = np.flatnonzero(np.isin(fold, others) & ~np.isin(fold, held))
        for g, k_nn in enumerate(neighbors_grid):
            knn = KNeighborsRegressor(n_neighbors=k_nn).fit(X[fit], y[fit])
            inner_err[g] += np.mean((y[val] - knn.predict(X[val])) ** 2)
    best = neighbors_grid[int(np.argmin(inner_err))]
    knn = KNeighborsRegressor(n_neighbors=best).fit(X[train], y[train])
    test_mse.append(np.mean((y[test] - knn.predict(X[test])) ** 2))
    chosen_k.append(best)

# %%
print("test MSE by fold:", np.round(test_mse, 3))
print("neighbors chosen:", chosen_k)
print("mean test MSE:", round(float(np.mean(test_mse)), 3))
