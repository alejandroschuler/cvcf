"""Error estimates for the screening classifier."""
import numpy as np
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression


def miss_rate(model, X_fit, y_fit, X_eval, y_eval):
    fitted = clone(model).fit(X_fit, y_fit)
    return (fitted.predict(X_eval) != y_eval).astype(float)


def nested_error(X, y, n_chunks=5, seed=0, model=None):
    model = LogisticRegression(C=1.0, max_iter=500) if model is None else model
    chunk = np.random.default_rng(seed).permutation(len(y)) % n_chunks
    members = [np.flatnonzero(chunk == v) for v in range(n_chunks)]

    outer_loss = [
        miss_rate(model, X[chunk != v], y[chunk != v], X[members[v]], y[members[v]])
        for v in range(n_chunks)
    ]
    inner_mean = [
        np.mean(
            [
                miss_rate(
                    model,
                    X[(chunk != v) & (chunk != j)],
                    y[(chunk != v) & (chunk != j)],
                    X[members[j]],
                    y[members[j]],
                ).mean()
                for j in range(n_chunks)
                if j != v
            ]
        )
        for v in range(n_chunks)
    ]

    outer_mean = np.array([loss.mean() for loss in outer_loss])
    gap = (np.array(inner_mean) - outer_mean) ** 2
    within = np.array([loss.var(ddof=1) / len(loss) for loss in outer_loss])
    return {
        "error": float(outer_mean.mean()),
        "mse_of_estimate": float(gap.mean() - within.mean()),
        "naive_se": float(np.sqrt(within.mean() / n_chunks)),
    }


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    X = rng.normal(size=(800, 12))
    y = (X[:, 0] + 0.5 * X[:, 1] + rng.logistic(size=800) > 0).astype(int)
    print(nested_error(X, y))
