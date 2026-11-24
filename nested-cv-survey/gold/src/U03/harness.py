import pathlib, nbformat
import sklearn.ensemble as se
here = pathlib.Path(__file__).parent

LOG = []
class CountingRF(se.RandomForestClassifier):
    def fit(self, X, y, *a, **k):
        LOG.append(len(X))
        return super().fit(X, y, *a, **k)
se.RandomForestClassifier = CountingRF

nb = nbformat.read(here / "plant" / "notebooks" / "forest_depth_selection.ipynb", as_version=4)
ns = {}
for cell in nb.cells:
    if cell.cell_type == "code":
        exec(cell.source, ns)
K, Kin, L = ns["n_outer"], ns["n_inner"], len(ns["depth_grid"]["max_depth"])
n = len(ns["y"])
inner_size = n * (K - 1) // K * (Kin - 1) // Kin
inner = sum(1 for s in LOG if s == inner_size)
expected = L * K * Kin
print("total fits", len(LOG), "inner fits", inner)
assert inner == expected, (inner, expected)
print("observed", inner, "expected", expected, "PASS")
