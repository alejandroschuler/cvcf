# %%
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss, roc_auc_score

# %%
# Simulated claims data: 40,000 rows, 12 features, noisy logistic outcome.
rng = np.random.default_rng(77)
n = 40_000
X = rng.normal(size=(n, 12))
logit = 0.8 * X[:, 0] - 0.6 * X[:, 1] * X[:, 2] + 0.5 * np.abs(X[:, 3]) - 0.4
y = rng.binomial(1, 1 / (1 + np.exp(-logit)))

# %%
# Split the rows into 5 chunks of equal size; each chunk is held out once.
K = 5
chunk_id = rng.permutation(n) % K

# %%
# The classifier keeps its default settings.  Early stopping is therefore
# left on "auto", which turns on for training sets above 10,000 rows.
rows = []
for v in range(K):
    train = chunk_id != v
    test = chunk_id == v
    clf = HistGradientBoostingClassifier(random_state=0)
    clf.fit(X[train], y[train])
    p = clf.predict_proba(X[test])[:, 1]
    rows.append((log_loss(y[test], p), roc_auc_score(y[test], p), clf.n_iter_))

# %%
loss, auc, n_iter = map(np.array, zip(*rows))
print("log loss per chunk:", loss.round(4))
print("AUC per chunk:", auc.round(4))
print("boosting iterations used:", n_iter)
