import sys
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from attfit.estimate import assign_groups, estimate_att

trial = pd.read_csv("data/processed/job_training_trial.csv")
a = trial.pop("treated").to_numpy().astype(float)
y = trial.pop("earnings_change").to_numpy()
X = trial.to_numpy(dtype=float)
e = np.full(len(y), 0.5)

group_id = assign_groups(len(y), 5, seed=3)
out = estimate_att(X, a, y, group_id, e)
print("ATT %.3f (se %.3f), depths %s" % (out["att"], out["se"], out["depths"]))
