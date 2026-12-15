"""Fold schemes for nested CV: standard (inner folds drawn anew) and Steiner (aligned when m = 2).

A split is a list with one entry per outer fold v:
    (test_idx, [(val_idx, train_idx, key), ...])
`key` names the inner training set. Two inner fits with the same key train on the
same rows, so a run can fit them once. Standard splits get a unique key per fit.
"""
from itertools import combinations
import numpy as np


def steiner_blocks(V, m):
    """Blocks of a Steiner system S(2, m, V) on labels 0..V-1."""
    if m == 2:
        blocks = [tuple(b) for b in combinations(range(V), 2)]
    elif (V, m) == (7, 3):
        blocks = [tuple(sorted((i + d) % 7 for d in (0, 1, 3))) for i in range(7)]
    elif (V, m) == (13, 4):
        blocks = [tuple(sorted((i + d) % 13 for d in (0, 1, 3, 9))) for i in range(13)]
    elif (V, m) == (9, 3):
        pts = [(x, y) for x in range(3) for y in range(3)]
        lab = {p: i for i, p in enumerate(pts)}
        lines = set()
        for (x0, y0) in pts:
            for (dx, dy) in [(0, 1), (1, 0), (1, 1), (1, 2)]:
                lines.add(tuple(sorted(lab[((x0 + t * dx) % 3, (y0 + t * dy) % 3)] for t in range(3))))
        blocks = sorted(lines)
    else:
        raise ValueError(f"no Steiner system coded for V={V}, m={m}")
    blocks = sorted(set(blocks))
    # every pair of labels in exactly one block
    count = {}
    for b in blocks:
        for pr in combinations(b, 2):
            count[pr] = count.get(pr, 0) + 1
    assert len(count) == V * (V - 1) // 2 and all(c == 1 for c in count.values())
    return blocks


def n_inner(V, m):
    return (V - 1) // (m - 1)


def outer_partition(n, V, rng):
    perm = rng.permutation(n)
    assert n % V == 0, "use n divisible by V so that folds are equal"
    return np.split(perm, V)


def make_split(n, V, m, kind, rng):
    """One random nested split. kind is 'steiner' (aligned if m = 2) or 'standard'.

    Both kinds have V outer folds of n/V rows and V' = (V-1)/(m-1) inner folds of
    n(m-1)/V rows, so inner fits train on n(V-m)/V rows in both.
    """
    P = outer_partition(n, V, rng)
    Vp = n_inner(V, m)
    out = []
    if kind == "steiner":
        blocks = steiner_blocks(V, m)
        for v in range(V):
            inner = []
            for B in blocks:
                if v not in B:
                    continue
                val = np.concatenate([P[u] for u in B if u != v])
                train = np.concatenate([P[u] for u in range(V) if u not in B])
                inner.append((val, train, ("blk", B)))
            assert len(inner) == Vp
            out.append((P[v], inner))
    elif kind == "standard":
        for v in range(V):
            rest = np.concatenate([P[u] for u in range(V) if u != v])
            Q = np.split(rng.permutation(rest), Vp)
            inner = []
            for j in range(Vp):
                train = np.concatenate([Q[i] for i in range(Vp) if i != j])
                inner.append((Q[j], train, ("std", v, j)))
            out.append((P[v], inner))
    else:
        raise ValueError(kind)
    return out
