"""Fold schemes for nested CV: rerandomized and Steiner (aligned when the block size m is 2).

A split is a list with one entry per outer fold v:
    (test_idx, [(val_idx, train_idx, key), ...])
`key` names the inner training set. Two inner fits with the same key train on
the same rows, so a run fits them once. Rerandomized splits get a unique key
for every fit.

When V does not divide n, the outer folds have floor(n/V) or ceil(n/V) rows.
"""
from itertools import combinations

import numpy as np


def steiner_blocks(V, m):
    """Blocks of a Steiner system S(2, m, V) on the labels 0, ..., V-1."""
    if m == 2:
        blocks = [tuple(b) for b in combinations(range(V), 2)]
    elif (V, m) == (7, 3):
        blocks = [tuple(sorted((i + d) % 7 for d in (0, 1, 3))) for i in range(7)]
    elif (V, m) == (13, 4):
        # the projective plane of order 3, from the perfect difference set {0, 1, 3, 9} mod 13
        blocks = [tuple(sorted((i + d) % 13 for d in (0, 1, 3, 9))) for i in range(13)]
    else:
        raise ValueError(f"no Steiner system coded for V={V}, m={m}")
    blocks = sorted(set(blocks))
    count = {}
    for b in blocks:
        for pr in combinations(b, 2):
            count[pr] = count.get(pr, 0) + 1
    assert len(count) == V * (V - 1) // 2 and all(c == 1 for c in count.values())
    return blocks


def n_inner(V, m):
    """Number of inner folds V' = (V - 1) / (m - 1)."""
    return (V - 1) // (m - 1)


def outer_partition(n, V, rng):
    return np.array_split(rng.permutation(n), V)


def make_split(n, V, m, kind, rng):
    """One random nested split; kind is 'steiner' or 'rerandomized'.

    The outer partition is the first draw from `rng`, so two calls with
    generators seeded alike share their outer folds.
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
    elif kind == "rerandomized":
        for v in range(V):
            rest = np.concatenate([P[u] for u in range(V) if u != v])
            Q = np.array_split(rng.permutation(rest), Vp)
            inner = []
            for j in range(Vp):
                train = np.concatenate([Q[i] for i in range(Vp) if i != j])
                inner.append((Q[j], train, ("std", v, j)))
            out.append((P[v], inner))
    else:
        raise ValueError(kind)
    return out
