"""Nested CV on one split, and the per-split estimates of the three aims.

`nested_fits` fits every inner and outer training set of a split, each
distinct Steiner block once, and predicts at every setting of the learner's
grid. The statistics then read columns of those predictions, so the full and
the stable libraries share one set of fits.

Each estimate is the mean over outer folds of a per-fold estimate, as in the
nested CV estimator (`eq:psihat`), which matters when the outer folds have
unequal sizes.
"""
import numpy as np


def nested_fits(split, Z, y, learner, views):
    """Fit every training set of `split` and predict.

    `views` are design matrices with the rows of Z, at which the outer fits
    predict their test rows; the first is Z itself. For the outcome regression
    the other two set the treatment column to 1 and to 0.

    Returns, for each outer fold, (test_idx, val_idx, val_pred, test_pred):
    val_idx stacks the rows of all inner validation folds, val_pred has shape
    (len(val_idx), G) at the observed design, and test_pred has shape
    (len(views), len(test_idx), G).
    """
    n = len(y)
    G = len(learner.grid)
    cache = {}
    out = []
    for test, inner in split:
        vi, vp = [], []
        for val, train, key in inner:
            if key[0] == "blk":
                if key not in cache:
                    held = np.setdiff1d(np.arange(n), train)
                    full = np.full((n, G), np.nan)
                    full[held] = learner.fit_predict(Z[train], y[train], Z[held])
                    cache[key] = full
                pv = cache[key][val]
            else:
                pv = learner.fit_predict(Z[train], y[train], Z[val])
            vi.append(val)
            vp.append(pv)
        rest = np.setdiff1d(np.arange(n), test)
        tp = learner.fit_predict(Z[rest], y[rest], np.vstack([W[test] for W in views]))
        out.append((test, np.concatenate(vi), np.vstack(vp), tp.reshape(len(views), len(test), G)))
    return out


def select(y_val, pred_val, cols):
    """The column among `cols` with the smallest inner CV squared error."""
    risk = ((y_val[:, None] - pred_val[:, cols]) ** 2).mean(0)
    return int(cols[int(np.argmin(risk))])


def tuned_error(mu, y, cols):
    """Aim (a): the error of the learner tuned over `cols`, and the column chosen in each outer fold."""
    chi, chosen = [], []
    for test, vi, vp, tp in mu:
        g = select(y[vi], vp, cols)
        chosen.append(g)
        chi.append(np.mean((y[test] - tp[0, :, g]) ** 2))
    return float(np.mean(chi)), chosen


def aipw(mu, pi, A, Y, cols_mu, cols_pi):
    """Aim (b): cross-fit AIPW estimate of the ATE, with an outcome regression of Y on (X, A)
    tuned over `cols_mu` and a propensity score tuned over `cols_pi` (squared error on A).

    Returns the estimate and the propensity column chosen in each outer fold.
    """
    chi, chosen = [], []
    for (test, vi, vp, tp), (_, _, vpi, tpi) in zip(mu, pi):
        g = select(Y[vi], vp, cols_mu)
        gp = select(A[vi].astype(float), vpi, cols_pi)
        chosen.append(gp)
        m1, m0, e = tp[1, :, g], tp[2, :, g], tpi[0, :, gp]
        a, y = A[test], Y[test]
        phi = m1 - m0 + a * (y - m1) / e - (1 - a) * (y - m0) / (1 - e)
        chi.append(phi.mean())
    return float(np.mean(chi)), chosen


def cv_mse(mu, y, g):
    """Aim (c): the nested CV estimate of the MSE of CV of Bates, Hastie and Tibshirani (2024)
    for the learner at column g, from one repetition and without their rescaling.

    Per outer fold v: (inner CV error - mean test loss)^2 - (sample variance of test losses) / |Z_v|.
    """
    chi = []
    for test, vi, vp, tp in mu:
        inner = np.mean((y[vi] - vp[:, g]) ** 2)
        loss = (y[test] - tp[0, :, g]) ** 2
        chi.append((inner - loss.mean()) ** 2 - loss.var(ddof=1) / len(loss))
    return float(np.mean(chi))
