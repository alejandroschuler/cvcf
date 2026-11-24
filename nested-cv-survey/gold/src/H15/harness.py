import pathlib, nbformat
here = pathlib.Path(__file__).parent
nb = nbformat.read(here / "plant" / "notebooks" / "oof_stacking_models.ipynb", as_version=4)
ns = {}
for cell in nb.cells:
    if cell.cell_type == "code":
        exec(cell.source, ns)
assert ns["oof"].shape == (800, 3) and (ns["meta"].coef_ >= 0).all()
print("ran without error PASS")
