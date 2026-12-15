# Simulation: is aligned and Steiner nested CV free?

Code for the simulation note `paper/notes/2026-12-03-aligned-cv-simulation.tex` (in the Overleaf project). The note compares aligned and Steiner nested CV with standard nested CV that has the same numbers and sizes of folds, for (a) the error of a tuned learner, (b) a cross-fit AIPW estimate of the ATE with tuned nuisances, and (c) the nested CV estimate of the MSE of CV of Bates, Hastie and Tibshirani (2024).

## Files

- `cvsim/folds.py`: outer and inner folds for the standard and Steiner schemes (aligned is Steiner with block size 2), and the Steiner systems used.
- `cvsim/learners.py`: ridge, k-NN, CART depth path, penalized logistic regression, and a discrete library. Each fits every setting of its grid on one training set.
- `cvsim/nested.py`: nested CV on one split (each Steiner inner fit is made once), and the three statistics.
- `cvsim/study.py`: the data-generating processes, grids, scenarios and one cell (one dataset, 8 splits, both schemes).
- `run.py`: runs any subset of the grid; one parquet file per dataset in `results/<VERSION>/` (a cache, ignored by git).
- `compact.py`: combines those files into one file per block and design in `record/<VERSION>/`, the record kept in git. `analyze.py` reads `results/` if it is there and `record/` otherwise.
- `analyze.py`: the summary table, the checks and both figures, in `output/`.
- `emit_note.py`: writes every figure, table and number of the note into `paper/notes/artefacts/` (numbers as `\wip...` and `\mth...` macros), so the note types no number by hand.
- `pilot_size.py`: the number of datasets each contrast needs, from a pilot.
- `diagnostics.py`: true risks of every learner setting, variance explained and overlap.

## Reproduce

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python numpy scipy scikit-learn pandas matplotlib joblib pyarrow jupyter tabulate
.venv/bin/python run.py --blocks reg --reps 0 5000 --jobs 10
.venv/bin/python run.py --blocks ate1 ate2 --reps 0 1500 --jobs 10
.venv/bin/python compact.py
.venv/bin/python analyze.py --figs
.venv/bin/python emit_note.py
cd ../paper && latexmk -pdf notes/2026-12-03-aligned-cv-simulation.tex
```

Each dataset's seed comes from its block, sample size and repetition, and each split's seed from those and the design, so any subset reruns alone and gives the same rows. Bump `VERSION` in `cvsim/study.py` when a DGP, grid or statistic changes, so that old results are not mixed in.

The full run took about 1 hour on 10 cores (18 minutes for the regression block, 39 for the ATE blocks).
