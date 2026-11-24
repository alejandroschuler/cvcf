import numpy as np
import pandas as pd
from sklearn.linear_model import LassoLarsIC
from sklearn.model_selection import KFold


def oof_predictions(X, y, n_folds=10, seed=0):
    pred = np.empty(len(y))
    n_selected = []
    for train, test in KFold(n_folds, shuffle=True, random_state=seed).split(X):
        mu, sd = X[train].mean(axis=0), X[train].std(axis=0)
        model = LassoLarsIC(criterion="bic").fit((X[train] - mu) / sd, y[train])
        pred[test] = model.predict((X[test] - mu) / sd)
        n_selected.append(int(np.sum(model.coef_ != 0)))
    return pred, n_selected


if __name__ == "__main__":
    expr = pd.read_csv("data/processed/expression_panel.csv")
    y = expr.pop("log_titre").to_numpy()
    X = expr.to_numpy(dtype=float)
    pred, n_selected = oof_predictions(X, y)
    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    print("out-of-fold R2:", round(r2, 3))
    print("genes kept per fold:", n_selected)
