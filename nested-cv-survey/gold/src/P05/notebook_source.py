# %%
import numpy as np
import pandas as pd
from sklearn.svm import SVR

# %%
rng = np.random.default_rng(42)
n, p, K = 600, 8, 5
X = rng.normal(size=(n, p))
y = np.tanh(X[:, 0]) + 0.5 * X[:, 1] * X[:, 2] + rng.normal(scale=0.4, size=n)
fold_id = rng.permutation(np.arange(n) % K)
C_grid = [0.1, 1.0, 10.0]

# %%
def sq_loss(model, idx):
    return np.mean((y[idx] - model.predict(X[idx])) ** 2)

pair_fits = {}

def get_fit(held, C):
    key = (frozenset(held), C)
    if key not in pair_fits:
        train = ~np.isin(fold_id, list(held))
        pair_fits[key] = SVR(C=C, epsilon=0.1).fit(X[train], y[train])
    return pair_fits[key]

# %%
rows = []
for v in range(K):
    inner = {C: np.mean([sq_loss(get_fit({v, j}, C), fold_id == j)
                         for j in range(K) if j != v]) for C in C_grid}
    best_C = min(inner, key=inner.get)
    train, test = fold_id != v, fold_id == v
    final = SVR(C=best_C, epsilon=0.1).fit(X[train], y[train])
    rows.append({"fold": v, "C": best_C, "test_mse": sq_loss(final, test)})
result = pd.DataFrame(rows)
print(result)
print("nested test error:", result.test_mse.mean())
