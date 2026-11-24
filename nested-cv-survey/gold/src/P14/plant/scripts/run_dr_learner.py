import sys
sys.path.insert(0, "src")

import pandas as pd

from hetfx.drlearn import assign_chunks, dr_learner

df = pd.read_csv("data/processed/coaching_trial.csv")
a = df.pop("coached").to_numpy().astype(float)
y = df.pop("score_gain").to_numpy()
X = df.to_numpy(dtype=float)

res = dr_learner(X, a, y, assign_chunks(len(y), 5, seed=12), "cache/nuisance_pairs")
print("ATE %.3f (se %.3f)" % (res["ate"], res["se"]))
