import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.tree import DecisionTreeClassifier

SEED = 0
DEPTHS = [2, 4, 8]


def nested_accuracy(X, y, n_folds=5, depths=DEPTHS):
    outer = KFold(n_splits=n_folds, shuffle=True, random_state=SEED)
    acc, best_depths = [], []
    for train, test in outer.split(X):
        inner = KFold(n_splits=n_folds - 1, shuffle=True, random_state=SEED)
        search = GridSearchCV(
            DecisionTreeClassifier(random_state=SEED),
            {"max_depth": depths},
            cv=inner,
            scoring="accuracy",
        )
        search.fit(X[train], y[train])
        acc.append(search.score(X[test], y[test]))
        best_depths.append(search.best_params_["max_depth"])
    return np.array(acc), best_depths


if __name__ == "__main__":
    df = pd.read_csv("data/processed/claims_features.csv")
    y = df["denied"].to_numpy()
    X = df.drop(columns="denied").to_numpy()
    acc, depth = nested_accuracy(X, y)
    print("accuracy", acc.round(3), "depth", depth)
