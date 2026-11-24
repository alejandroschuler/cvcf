import numpy as np
import pandas as pd

from nuisance import fit_and_save, load_and_estimate

df = pd.read_csv("data/processed/dose_response.csv")
a = df["dose"].to_numpy()
y = df["response"].to_numpy()
X = df.drop(columns=["dose", "response"]).to_numpy()

folds = np.random.default_rng(42).permutation(len(y)) % 5

fit_and_save(X, a, y, folds, out_dir="artifacts/nuisance_fits")
theta, se = load_and_estimate(X, a, y, folds, out_dir="artifacts/nuisance_fits")
print(f"effect of dose: {theta:.3f} (se {se:.3f})")
