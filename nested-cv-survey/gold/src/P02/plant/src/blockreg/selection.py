"""Leaf-size selection for a random forest, with nested block rotation.

Rows are assigned to B blocks.  Block b is held out once as the outer test
set.  Inside the remaining blocks, each other block j serves as the
validation set for the leaf size.
"""
import itertools

import numpy as np
from sklearn.ensemble import RandomForestRegressor

LEAF_GRID = (1, 5, 20)


def assign_blocks(n, n_blocks, seed=0):
    rng = np.random.default_rng(seed)
    return rng.permutation(np.arange(n) % n_blocks)


def _forest(leaf, seed=0):
    return RandomForestRegressor(n_estimators=30, min_samples_leaf=leaf,
                                 random_state=seed, n_jobs=1)


def _mse(model, X, y):
    return float(np.mean((y - model.predict(X)) ** 2))


def validation_losses(X, y, block_id, leaf_grid=LEAF_GRID):
    """Return loss[v, j, l]: loss on block j of the forest with leaf_grid[l]
    that is trained without blocks v and j (outer block v, validation block j).
    """
    B = int(block_id.max()) + 1
    loss = np.full((B, B, len(leaf_grid)), np.nan)
    # The training rows for (v, j) and for (j, v) are the same rows, so one
    # forest per unordered pair gives both entries.  Each forest is fitted
    # once and scored on both left-out blocks.
    for v, j in itertools.combinations(range(B), 2):
        train = (block_id != v) & (block_id != j)
        for l, leaf in enumerate(leaf_grid):
            model = _forest(leaf).fit(X[train], y[train])
            for outer_b, val_b in ((v, j), (j, v)):
                idx = block_id == val_b
                loss[outer_b, val_b, l] = _mse(model, X[idx], y[idx])
    return loss


def nested_block_error(X, y, block_id, leaf_grid=LEAF_GRID):
    B = int(block_id.max()) + 1
    loss = validation_losses(X, y, block_id, leaf_grid)
    chosen, test_loss = [], []
    for v in range(B):
        # average the validation losses over the other blocks, pick the best leaf
        inner = np.nanmean(loss[v], axis=0)
        leaf = leaf_grid[int(np.argmin(inner))]
        train = block_id != v
        model = _forest(leaf).fit(X[train], y[train])
        idx = block_id == v
        chosen.append(leaf)
        test_loss.append(_mse(model, X[idx], y[idx]))
    return {"chosen_leaf": chosen, "block_loss": np.array(test_loss),
            "test_error": float(np.mean(test_loss))}
