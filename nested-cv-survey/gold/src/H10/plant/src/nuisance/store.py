import os

import joblib
import numpy as np
from sklearn.linear_model import LassoCV


def _paths(out_dir, k):
    return (
        os.path.join(out_dir, f"outcome_fold{k}.joblib"),
        os.path.join(out_dir, f"treatment_fold{k}.joblib"),
    )


def fit_and_save(X, a, y, folds, out_dir):
    """Fit the two nuisance regressions on the training part of each fold and save them.

    LassoCV chooses its penalty with its own default internal split of the
    training rows.  The fitted models are written to disk so that the (slow)
    fitting step and the estimation step can be run separately.
    """
    os.makedirs(out_dir, exist_ok=True)
    for k in np.unique(folds):
        train = folds != k
        m_hat = LassoCV(max_iter=5000).fit(X[train], y[train])
        e_hat = LassoCV(max_iter=5000).fit(X[train], a[train])
        p_m, p_e = _paths(out_dir, k)
        joblib.dump(m_hat, p_m)
        joblib.dump(e_hat, p_e)


def load_and_estimate(X, a, y, folds, out_dir):
    """Reload the saved fold models and compute the partially linear effect estimate."""
    res_y = np.empty(len(y))
    res_a = np.empty(len(y))
    for k in np.unique(folds):
        test = folds == k
        p_m, p_e = _paths(out_dir, k)
        m_hat = joblib.load(p_m)
        e_hat = joblib.load(p_e)
        res_y[test] = y[test] - m_hat.predict(X[test])
        res_a[test] = a[test] - e_hat.predict(X[test])
    theta = np.sum(res_a * res_y) / np.sum(res_a ** 2)
    psi = res_a * (res_y - theta * res_a)
    se = np.sqrt(np.mean(psi ** 2) / np.mean(res_a ** 2) ** 2 / len(y))
    return theta, se
