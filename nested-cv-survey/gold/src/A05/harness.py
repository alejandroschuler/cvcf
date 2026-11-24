import pathlib, nbformat
import numpy as np
import sklearn.neighbors as sn
here = pathlib.Path(__file__).parent

LOG = []
class CountingKNN(sn.KNeighborsRegressor):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
sn.KNeighborsRegressor = CountingKNN

nb = nbformat.read(here / "plant" / "notebooks" / "knn_neighbors_selection.ipynb", as_version=4)
ns = {}
for cell in nb.cells:
    if cell.cell_type == "code":
        exec(cell.source, ns)
n, K, L = ns["n"], ns["K"], len(ns["neighbors_grid"])
inner_size = n * (K - 3) // K     # two of the five folds fit, two validate, one is outer test
inner = sum(1 for s in LOG if s == inner_size)
expected = L * K * 2
print("total fits", len(LOG), "inner fits", inner)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
