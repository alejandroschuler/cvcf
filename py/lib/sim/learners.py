"""Learners with a tuning grid. Each fits every setting of its grid on one
training set and predicts at every setting:
fit_predict(Xtr, ytr, Xte) -> array of shape (len(Xte), len(grid)).

With prob=True a learner predicts P(Y = 1 | X), truncated to
[trunc, 1 - trunc], for propensity scores.
"""
import numpy as np
import sklearn
from sklearn.tree import DecisionTreeRegressor

# The inputs are finite arrays built here, so scikit-learn's checks of each small
# fit only cost time; skipping them changes no prediction.
sklearn.set_config(assume_finite=True, skip_parameter_validation=True)


class Ridge:
    """Ridge regression on main terms with an unpenalized intercept, the whole path from one SVD.

    A penalty of 0 gives ordinary least squares.
    """

    def __init__(self, lambdas, name="ridge"):
        self.lambdas = np.asarray(lambdas, float)
        self.grid = [f"{name}(lam={l:g})" for l in self.lambdas]

    def fit_predict(self, Xtr, ytr, Xte):
        xm, ym = Xtr.mean(0), ytr.mean()
        U, s, Vt = np.linalg.svd(Xtr - xm, full_matrices=False)
        uy = U.T @ (ytr - ym)
        shrink = s[:, None] / (s[:, None] ** 2 + self.lambdas[None, :])
        coef = Vt.T @ (shrink * uy[:, None])
        return (Xte - xm) @ coef + ym


class Tree:
    """CART grown to the largest depth of the grid and cut at every depth of the grid.

    CART chooses each split greedily from the root down, so the tree grown to
    depth d is the deeper tree cut at depth d: a row's prediction at depth d is
    the mean of the node where it stops after d splits. With prob=True it is a
    classification tree: on a 0/1 outcome the squared-error impurity is half
    the Gini impurity, so the splits are the same, and the node means are the
    class proportions.
    """

    def __init__(self, depths, prob=False, trunc=0.025):
        self.depths = list(depths)
        self.grid = [f"tree(depth={d})" for d in self.depths]
        self.prob, self.trunc = prob, trunc

    def fit_predict(self, Xtr, ytr, Xte):
        t = DecisionTreeRegressor(max_depth=max(self.depths), random_state=0).fit(Xtr, ytr).tree_
        left, right, feat, thr = t.children_left, t.children_right, t.feature, t.threshold
        val = t.value[:, 0, 0]
        Xf = Xte.astype(np.float32)  # sklearn compares float32 features with the thresholds
        rows = np.arange(len(Xte))
        node = np.zeros(len(Xte), int)
        at_depth = [node]
        while True:
            leaf = left[node] == -1
            if leaf.all():
                break
            go_left = Xf[rows, np.maximum(feat[node], 0)] <= thr[node]
            node = np.where(leaf, node, np.where(go_left, left[node], right[node]))
            at_depth.append(node)
        pred = np.column_stack([val[at_depth[min(d, len(at_depth) - 1)]] for d in self.depths])
        if self.prob:
            pred = np.clip(pred, self.trunc, 1 - self.trunc)
        return pred


class Logistic:
    """L2-penalized logistic regression on main terms at every inverse penalty C of the grid.

    Minimizes 0.5 ||w||^2 + C * (sum of log losses), with an unpenalized
    intercept (the objective of scikit-learn's LogisticRegression), by damped
    Newton steps, warm started along the grid from the strongest penalty.
    """

    def __init__(self, Cs, trunc=0.025):
        self.Cs = list(Cs)
        self.grid = [f"logit(C={c:g})" for c in self.Cs]
        self.trunc = trunc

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
        beta = np.zeros(Z.shape[1])
        pred = np.empty((len(Xte), len(self.Cs)))
        for j in np.argsort(self.Cs):
            beta = self._fit(Z, ytr.astype(float), self.Cs[j], beta)
            pred[:, j] = 1 / (1 + np.exp(-(Zt @ beta)))
        return np.clip(pred, self.trunc, 1 - self.trunc)


class Library:
    """The union of several learners' grids; selection picks one column."""

    def __init__(self, learners):
        self.learners = learners
        self.grid = [g for L in learners for g in L.grid]

    def fit_predict(self, Xtr, ytr, Xte):
        return np.column_stack([L.fit_predict(Xtr, ytr, Xte) for L in self.learners])

    def cols(self, prefix):
        return np.array([i for i, g in enumerate(self.grid) if g.startswith(prefix)])

    def col(self, label):
        return self.grid.index(label)
