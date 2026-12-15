"""Nested CV on one split, and the three statistics of the study.

nested_preds fits every inner and outer training set of a split, once per distinct
inner training set (the Steiner/aligned caching of the paper), and returns
predictions for every setting of the learner's grid. The statistics then read
column subsets of those predictions, so several scenarios share one set of fits.
"""
import numpy as np


def nested_preds(split, X, y, learner, train_mask=None):
    """Return, for each outer fold, (test_idx, val_idx, val_pred, test_pred).

    val_idx stacks the rows of all inner validation folds (each row once), val_pred is
    (len(val_idx), G) and test_pred is (len(test_idx), G), with G the grid size.
    train_mask restricts every fit to rows where it is True (one arm, for a T-learner);
    predictions are still made for every row.
    """
    n = len(y)
    if train_mask is None:
        train_mask = np.ones(n, bool)
    cache = {}
    out = []
    for test, inner in split:
        vi, vp = [], []
        for val, train, key in inner:
            tr = train[train_mask[train]]
            if key[0] == "blk":
                if key not in cache:
                    held = np.setdiff1d(np.arange(n), train)
                    full = np.full((n, len(learner.grid)), np.nan)
                    full[held] = learner.fit_predict(X[tr], y[tr], X[held])
                    cache[key] = full
                pv = cache[key][val]
            else:
                pv = learner.fit_predict(X[tr], y[tr], X[val])
            vi.append(val)
            vp.append(pv)
        rest = np.setdiff1d(np.arange(n), test)
        rest = rest[train_mask[rest]]
        tp = learner.fit_predict(X[rest], y[rest], X[test])
        out.append((test, np.concatenate(vi), np.vstack(vp), tp))
    return out


def tuned_error(preds, y, cols):
    """Aim (a): nested CV estimate of the error of the tuned learner (squared error).

    For each outer fold, choose among the settings `cols` the one with the smallest
    inner CV risk, and score the outer fit at that setting on the test fold.
    Returns the estimate and the chosen column for each outer fold.
    """
    cols = np.asarray(cols)
    losses, choice = [], []
    for test, vi, vp, tp in preds:
        risk = ((y[vi, None] - vp[:, cols]) ** 2).mean(0)
        g = cols[int(np.argmin(risk))]
        choice.append(int(g))
        losses.append((y[test] - tp[:, g]) ** 2)
    return float(np.concatenate(losses).mean()), choice


def bates_ncv(preds, y, g):
    """Aim (c): nested CV of Bates, Hastie and Tibshirani (2024) at setting g (no tuning).

    Returns MSE_hat, their estimate of the MSE of the CV point estimate before the
    (K-1)/K rescaling and the truncation; Err_NCV, the mean inner loss; and Err_CV,
    plain V-fold CV from the outer fits.
    """
    a, b, ein_all, eout_all = [], [], [], []
    for test, vi, vp, tp in preds:
        ein = (y[vi] - vp[:, g]) ** 2
        eout = (y[test] - tp[:, g]) ** 2
        a.append((ein.mean() - eout.mean()) ** 2)
        b.append(eout.var(ddof=1) / len(eout))
        ein_all.append(ein)
        eout_all.append(eout)
    return {
        "mse_hat": float(np.mean(a) - np.mean(b)),
        "err_ncv": float(np.concatenate(ein_all).mean()),
        "err_cv": float(np.concatenate(eout_all).mean()),
    }


def aipw(p1, p0, pp, A, Y, cols_mu, cols_pi):
    """Aim (b): cross-fit AIPW estimate of the ATE with nuisances tuned by inner CV.

    p1, p0, pp are nested_preds for the arm-1 and arm-0 outcome regressions (a
    T-learner: each fit uses one arm's rows) and for the propensity score, all on the
    same split. Each arm's outcome regression is tuned over cols_mu on its own arm's
    inner validation rows (squared error); the propensity score is tuned over cols_pi
    on the inner Brier score. Returns the estimate and its influence-function SE.
    """
    cols_mu, cols_pi = np.asarray(cols_mu), np.asarray(cols_pi)
    phi = np.empty(len(Y))
    for (test, vi, v1, t1), (_, _, v0, t0), (_, _, vpi, tpi) in zip(p1, p0, pp):
        av, yv = A[vi], Y[vi]
        g1 = cols_mu[np.argmin(((yv[av == 1, None] - v1[av == 1][:, cols_mu]) ** 2).mean(0))]
        g0 = cols_mu[np.argmin(((yv[av == 0, None] - v0[av == 0][:, cols_mu]) ** 2).mean(0))]
        gp = cols_pi[np.argmin(((av[:, None] - vpi[:, cols_pi]) ** 2).mean(0))]
        m1, m0, e = t1[:, g1], t0[:, g0], tpi[:, gp]
        a, yt = A[test], Y[test]
        phi[test] = m1 - m0 + a * (yt - m1) / e - (1 - a) * (yt - m0) / (1 - e)
    return float(phi.mean()), float(phi.std(ddof=1) / np.sqrt(len(phi)))
