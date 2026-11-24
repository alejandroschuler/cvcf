import sys, os, time, json, collections
import numpy as np

RECORDS = []


def count_fits(*classes):
    for cls in classes:
        orig = cls.fit

        def fit(self, X, y, *a, _orig=orig, _name=cls.__name__, **k):
            RECORDS.append((_name, len(X)))
            return _orig(self, X, y, *a, **k)
        cls.fit = fit


def tally(n_inner_rows):
    out = collections.Counter()
    for name, rows in RECORDS:
        if rows == n_inner_rows:
            out[name] += 1
    return out


def total(name):
    return sum(1 for r in RECORDS if r[0] == name)


def report(item, K, L, expected, observed):
    ok = observed == expected
    print(f"{item}: K={K} L={L} expected_inner_fits={expected} observed_inner_fits={observed} passed={ok}")
    assert ok
import json
def run_notebook(path, cwd):
    nb = json.load(open(path))
    code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    old = os.getcwd(); os.chdir(cwd)
    ns = {"__name__": "__nb__"}
    try:
        exec(compile(code, path, "exec"), ns)
    finally:
        os.chdir(old)
    return ns
import shutil, tempfile
from sklearn.linear_model import Ridge
here = os.path.dirname(os.path.abspath(__file__))
count_fits(Ridge)
t = time.time()
with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(os.path.join(here, "plant"), os.path.join(tmp, "plant"))
    ns = run_notebook(os.path.join(tmp, "plant", "notebooks", "policy_value_blocks.ipynb"),
                      os.path.join(tmp, "plant", "notebooks"))
n, K, L = len(ns["y"]), 5, 3
inner = tally(n * (K - 2) // K)["Ridge"]
print("outer fits:", total("Ridge") - inner, "time %.1fs" % (time.time() - t))
report("P12", K, L, L * K * (K - 1) // 2, inner)
