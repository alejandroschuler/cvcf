"""Steiner systems S(2, m, V) and three nested fold schemes that share one outer partition.

Schemes:
  steiner       for each block B that holds v, the inner fold of v is the union
                of the outer folds in B other than v. Each block's inner fit is
                shared by the m outer folds of the block.
  rerandomized  the inner folds of v are a fresh uniform partition of the rows
                outside v, drawn independently for each v.
  hybrid        the inner folds of v are a fresh uniform grouping of the other
                V - 1 outer folds into V' groups of m - 1 folds, drawn
                independently for each v. Like Steiner, it keeps every outer fold
                whole in every inner partition; unlike Steiner, it shares no
                inner fit between outer folds and its groupings are not
                balanced. With m = 2 it is the Steiner scheme.

A split is a list over outer folds v of (test_idx, [(val_idx, train_idx, key), ...]),
the format of sim.folds. Two inner fits with the same key train on the same rows.
"""
from itertools import combinations, product

import numpy as np


def _checked(blocks, V, m):
    """The blocks, sorted, after checking that every pair of labels lies in exactly one block."""
    blocks = sorted(set(tuple(sorted(b)) for b in blocks))
    assert all(len(b) == m for b in blocks)
    count = {}
    for b in blocks:
        for pr in combinations(b, 2):
            count[pr] = count.get(pr, 0) + 1
    assert len(count) == V * (V - 1) // 2 and all(c == 1 for c in count.values()), (V, m)
    return blocks


def projective_plane(q):
    """PG(2, q) for a prime q: q^2 + q + 1 points, lines of q + 1 points."""
    pts = []
    for v in product(range(q), repeat=3):
        if any(v):
            i = next(k for k in range(3) if v[k])
            inv = pow(v[i], -1, q)
            w = tuple((x * inv) % q for x in v)
            if w not in pts:
                pts.append(w)
    idx = {p: k for k, p in enumerate(pts)}
    return [tuple(idx[p] for p in pts if sum(a * b for a, b in zip(L, p)) % q == 0) for L in pts]


def affine_plane(q):
    """AG(2, q) for a prime q: q^2 points, lines of q points."""
    pt = lambda x, y: x * q + y  # noqa: E731
    lines = [tuple(pt(x, (a * x + b) % q) for x in range(q)) for a in range(q) for b in range(q)]
    return lines + [tuple(pt(c, y) for y in range(q)) for c in range(q)]


def steiner_blocks(V, m):
    """The blocks of a Steiner system S(2, m, V) on the labels 0, ..., V - 1."""
    if m == 2:
        blocks = list(combinations(range(V), 2))
    elif (V, m) == (7, 3):
        blocks = projective_plane(2)
    elif (V, m) == (9, 3):
        blocks = affine_plane(3)
    elif (V, m) == (13, 3):
        # the cyclic Steiner triple system from the base blocks {0, 1, 4} and {0, 2, 7} mod 13
        blocks = [tuple((i + d) % 13 for d in base) for base in ((0, 1, 4), (0, 2, 7)) for i in range(13)]
    elif (V, m) == (13, 4):
        blocks = projective_plane(3)
    elif (V, m) == (25, 5):
        blocks = affine_plane(5)
    else:
        raise ValueError(f"no Steiner system coded for V={V}, m={m}")
    return _checked(blocks, V, m)


def n_inner(V, m):
    """The number of inner folds V' = (V - 1) / (m - 1)."""
    return (V - 1) // (m - 1)


def make_splits(n, V, m, rng, blocks):
    """One outer partition, and the nested split of each scheme on it.

    Returns (P, splits): P is the list of outer folds, and splits maps each
    scheme to its split. The outer partition is the first draw from rng. The
    hybrid split is left out when m = 2, where it equals the Steiner split.
    """
    P = np.array_split(rng.permutation(n), V)
    Vp = n_inner(V, m)
    splits = {"steiner": [], "rerandomized": []}
    if m > 2:
        splits["hybrid"] = []
    for v in range(V):
        others = [u for u in range(V) if u != v]
        inner = []
        for B in blocks:
            if v in B:
                val = np.concatenate([P[u] for u in B if u != v])
                train = np.concatenate([P[u] for u in range(V) if u not in B])
                inner.append((val, train, ("blk", B)))
        splits["steiner"].append((P[v], inner))
        rest = np.concatenate([P[u] for u in others])
        Q = np.array_split(rng.permutation(rest), Vp)
        splits["rerandomized"].append(
            (P[v], [(Q[j], np.concatenate([Q[i] for i in range(Vp) if i != j]), ("std", v, j)) for j in range(Vp)])
        )
        if m > 2:
            perm = rng.permutation(others)
            G = [np.concatenate([P[u] for u in perm[j * (m - 1):(j + 1) * (m - 1)]]) for j in range(Vp)]
            splits["hybrid"].append(
                (P[v], [(G[j], np.concatenate([G[i] for i in range(Vp) if i != j]), ("hyb", v, j)) for j in range(Vp)])
            )
    return P, splits
