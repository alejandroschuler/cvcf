import pathlib, nbformat
import sklearn.ensemble as se
here = pathlib.Path(__file__).parent

MODELS = []
class RecordingHGB(se.HistGradientBoostingClassifier):
    def fit(self, X, y, *a, **k):
        super().fit(X, y, *a, **k)
        MODELS.append((self, len(X)))
        return self
se.HistGradientBoostingClassifier = RecordingHGB

nb = nbformat.read(here / "plant" / "notebooks" / "claims_chunk_error.ipynb", as_version=4)
ns = {}
for cell in nb.cells:
    if cell.cell_type == "code":
        exec(cell.source, ns)
assert ns["n"] == 40_000 and len(MODELS) == ns["K"] == 5
for model, n_train in MODELS:
    assert model.early_stopping == "auto" and n_train > 10_000
    assert hasattr(model, "validation_score_")
    assert model.n_iter_ < model.max_iter, (model.n_iter_, model.max_iter)
print("n_iter_:", [m.n_iter_ for m, _ in MODELS])
print("default holdout active in all 5 fits PASS")
