import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis


def leave_pair_out_auc(X, y, max_pairs=None, seed=0):
    pos = np.flatnonzero(y == 1)
    neg = np.flatnonzero(y == 0)
    pairs = [(i, j) for i in pos for j in neg]
    if max_pairs is not None and max_pairs < len(pairs):
        rng = np.random.default_rng(seed)
        pick = rng.choice(len(pairs), size=max_pairs, replace=False)
        pairs = [pairs[t] for t in pick]
    wins = 0.0
    for i, j in pairs:
        keep = np.ones(len(y), dtype=bool)
        keep[[i, j]] = False
        lda = LinearDiscriminantAnalysis().fit(X[keep], y[keep])
        s_pos, s_neg = lda.decision_function(X[[i, j]])
        wins += (s_pos > s_neg) + 0.5 * (s_pos == s_neg)
    return wins / len(pairs)


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    y = np.r_[np.ones(30), np.zeros(70)].astype(int)
    X = rng.normal(size=(100, 8)) + 0.8 * y[:, None] * (np.arange(8) < 3)
    print("leave-pair-out AUC:", round(leave_pair_out_auc(X, y, max_pairs=1500), 3))
