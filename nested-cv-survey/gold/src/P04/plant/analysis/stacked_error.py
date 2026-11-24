"""Test error of a non-negative stack of three regressors.

Rows are split into C chunks.  For outer chunk v, the stacking weights are
fitted on predictions for the other chunks j.  Those predictions come from
models trained without chunks v and j.  The models for (v, j) and (j, v) are
trained on the same rows, so each unordered pair is fitted once and its models
predict on both left-out chunks.
"""
import itertools

import numpy as np
from scipy.optimize import nnls
from sklearn.linear_model import Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor

BASE = {
    "ridge": lambda: Ridge(alpha=3.0),
    "knn": lambda: KNeighborsRegressor(n_neighbors=15),
    "tree": lambda: DecisionTreeRegressor(max_depth=4, random_state=0),
}


def assign_chunks(n, n_chunks, seed=0):
    return np.random.default_rng(seed).permutation(np.arange(n) % n_chunks)


def pair_predictions(X, y, chunk_id):
    C = int(chunk_id.max()) + 1
    preds = {}
    for v, j in itertools.combinations(range(C), 2):
        train = (chunk_id != v) & (chunk_id != j)
        models = [make().fit(X[train], y[train]) for make in BASE.values()]
        # preds[(a, b)]: predictions on chunk b from the fit that leaves out a and b
        for a, b in ((v, j), (j, v)):
            Xb = X[chunk_id == b]
            preds[(a, b)] = np.column_stack([m.predict(Xb) for m in models])
    return preds


def nested_stack_error(X, y, chunk_id):
    C = int(chunk_id.max()) + 1
    preds = pair_predictions(X, y, chunk_id)
    weights, losses = [], []
    for v in range(C):
        Z = np.vstack([preds[(v, j)] for j in range(C) if j != v])
        target = np.concatenate([y[chunk_id == j] for j in range(C) if j != v])
        w, _ = nnls(Z, target)
        w = w / w.sum() if w.sum() > 0 else np.full(len(w), 1 / len(w))
        train, test = chunk_id != v, chunk_id == v
        fitted = [make().fit(X[train], y[train]) for make in BASE.values()]
        blend = np.column_stack([m.predict(X[test]) for m in fitted]) @ w
        weights.append(w)
        losses.append(np.mean((y[test] - blend) ** 2))
    return {"weights": np.array(weights), "chunk_loss": np.array(losses),
            "test_error": float(np.mean(losses))}


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    X = rng.normal(size=(600, 8))
    y = np.sin(X[:, 0]) + X[:, 1] ** 2 + rng.normal(scale=0.5, size=600)
    print(nested_stack_error(X, y, assign_chunks(600, 5, seed=5)))
