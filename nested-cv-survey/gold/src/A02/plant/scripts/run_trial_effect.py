import numpy as np
import pandas as pd

from effectkit import aipw_crossfit

trial = pd.read_csv("data/processed/trial_outcomes.csv")
treat = trial["arm"].to_numpy(dtype=float)
y = trial["biomarker_12wk"].to_numpy()
X = trial.drop(columns=["arm", "biomarker_12wk"]).to_numpy(dtype=float)

est, se = aipw_crossfit(X, treat, y, n_folds=5, p_treat=0.5, seed=2024)
print(f"ATE {est:.3f}  (se {se:.3f})  95% CI [{est - 1.96 * se:.3f}, {est + 1.96 * se:.3f}]")
