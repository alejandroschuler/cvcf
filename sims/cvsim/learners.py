"""Learners with a tuning grid. Each fits every setting on one training set and
returns predictions for every setting: fit_predict(Xtr, ytr, Xte) -> (n_te, n_grid).

Regression learners predict E[Y|X]. With prob=True a learner predicts P(Y=1|X),
truncated to [trunc, 1 - trunc], for propensity scores.
"""
import numpy as np
from sklearn.tree import DecisionTreeRegressor


class Ridge:
    """Ridge regression on main terms with an unpenalized intercept, whole path at once."""

    def __init__(self, lambdas, prob=False, trunc=0.01):
        self.lambdas = np.asarray(lambdas, float)
        self.grid = [f"ridge(lam={l:g})" for l in self.lambdas]
        self.prob, self.trunc = prob, trunc

    def fit_predict(self, Xtr, ytr, Xte):
        xm, ym = Xtr.mean(0), ytr.mean()
        U, s, Vt = np.linalg.svd(Xtr - xm, full_matrices=False)
        uy = U.T @ (ytr - ym)
        shrink = s[:, None] / (s[:, None] ** 2 + self.lambdas[None, :])  # (r, L)
        coef = Vt.T @ (shrink * uy[:, None])  # (p, L)
        pred = (Xte - xm) @ coef + ym
        if self.prob:
            pred = np.clip(pred, self.trunc, 1 - self.trunc)
        return pred


class KNN:
    """k-nearest-neighbour regression for every k in the grid from one neighbour search."""

    def __init__(self, ks, prob=False, trunc=0.01):
        self.ks = np.asarray(ks, int)
        self.grid = [f"knn(k={k})" for k in self.ks]
        self.prob, self.trunc = prob, trunc

    def fit_predict(self, Xtr, ytr, Xte):
        kmax = min(self.ks.max(), len(ytr))
        # brute-force squared distances; continuous covariates, so no ties
        d2 = (Xte ** 2).sum(1)[:, None] + (Xtr ** 2).sum(1)[None, :] - 2 * Xte @ Xtr.T
        idx = np.argpartition(d2, kmax - 1, axis=1)[:, :kmax]
        idx = np.take_along_axis(idx, np.argsort(np.take_along_axis(d2, idx, 1), axis=1), 1)
        cs = np.cumsum(ytr[idx], axis=1)
        ks = np.minimum(self.ks, kmax)
        pred = cs[:, ks - 1] / ks[None, :]
        if self.prob:
            pred = np.clip(pred, self.trunc, 1 - self.trunc)
        return pred


class Tree:
    """CART regression tree for every max depth in the grid (None = grow fully).

    CART chooses each split greedily from the root down, so the tree grown to depth d
    is the fully grown tree cut at depth d. We fit the full tree once and predict at
    every depth with the mean of the node where a row stops. This matches fitting
    each depth separately except for tie-breaks between exactly equal splits.
    """

    def __init__(self, depths, min_leaf=1, prob=False, trunc=0.01):
        self.depths = list(depths)
        self.min_leaf = min_leaf
        self.grid = [f"tree(depth={d})" for d in self.depths]
        self.prob, self.trunc = prob, trunc

    def fit_predict(self, Xtr, ytr, Xte):
        t = DecisionTreeRegressor(min_samples_leaf=self.min_leaf, random_state=0).fit(Xtr, ytr).tree_
        left, right, feat, thr = t.children_left, t.children_right, t.feature, t.threshold
        val = t.value[:, 0, 0]
        Xf = Xte.astype(np.float32)  # sklearn compares float32 features with the thresholds
        rows = np.arange(len(Xte))
        node = np.zeros(len(Xte), int)
        at_depth = [node]  # node where each row is after d splits
        while True:
            leaf = left[node] == -1
            if leaf.all():
                break
            go_left = Xf[rows, np.maximum(feat[node], 0)] <= thr[node]
            node = np.where(leaf, node, np.where(go_left, left[node], right[node]))
            at_depth.append(node)
        cols = [val[at_depth[len(at_depth) - 1 if d is None else min(d, len(at_depth) - 1)]]
                for d in self.depths]
        pred = np.column_stack(cols)
        if self.prob:
            pred = np.clip(pred, self.trunc, 1 - self.trunc)
        return pred


class Library:
    """Discrete selection over the union of several learners' grids."""

    def __init__(self, learners):
        self.learners = learners
        self.grid = [g for L in learners for g in L.grid]

    def fit_predict(self, Xtr, ytr, Xte):
        return np.column_stack([L.fit_predict(Xtr, ytr, Xte) for L in self.learners])


class Logistic:
    """L2-penalized logistic regression on main terms for every C in the grid.

    Minimizes 0.5 ||w||^2 + C * sum of log losses, with an unpenalized intercept (the
    objective of scikit-learn's LogisticRegression), by damped Newton steps, warm
    started along the grid from the strongest penalty.
    """

    def __init__(self, Cs, trunc=0.01):
        self.Cs = list(Cs)
        self.grid = [f"logit(C={c:g})" for c in self.Cs]
        self.prob, self.trunc = True, trunc

    @staticmethod
    def _fit(Z, y, C, beta):
        pen = np.full(Z.shape[1], 1.0 / C)
        pen[0] = 0.0

        def obj(b):
            eta = Z @ b
            return np.sum(np.logaddexp(0, eta) - y * eta) + 0.5 * np.sum(pen * b * b)

        f = obj(beta)
        for _ in range(100):
            p = 1 / (1 + np.exp(-(Z @ beta)))
            g = Z.T @ (p - y) + pen * beta
            H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen) + 1e-10 * np.eye(len(beta))
            step = np.linalg.solve(H, g)
            t = 1.0
            while True:
                nb = beta - t * step
                nf = obj(nb)
                if nf <= f + 1e-12 or t < 1e-8:
                    break
                t /= 2
            beta, f_old, f = nb, f, nf
            if np.max(np.abs(t * step)) < 1e-10 or abs(f_old - f) < 1e-12:
                break
        return beta

    def fit_predict(self, Xtr, ytr, Xte):
        Z = np.column_stack([np.ones(len(Xtr)), Xtr])
        Zt = np.column_stack([np.ones(len(Xte)), Xte])
        order = np.argsort(self.Cs)
        beta = np.zeros(Z.shape[1])
        pred = np.empty((len(Xte), len(self.Cs)))
        for j in order:
            beta = self._fit(Z, ytr.astype(float), self.Cs[j], beta)
            pred[:, j] = 1 / (1 + np.exp(-(Zt @ beta)))
        return np.clip(pred, self.trunc, 1 - self.trunc)
