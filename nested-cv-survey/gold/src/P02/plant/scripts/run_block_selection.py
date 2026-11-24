import sys
sys.path.insert(0, "src")

import pandas as pd

from blockreg.selection import assign_blocks, nested_block_error

soil = pd.read_csv("data/processed/soil_samples.csv")
y = soil.pop("organic_carbon").to_numpy()
X = soil.to_numpy(dtype=float)

block_id = assign_blocks(len(y), n_blocks=5, seed=11)
res = nested_block_error(X, y, block_id)
print("chosen leaf sizes:", res["chosen_leaf"])
print("test error: %.4f" % res["test_error"])
