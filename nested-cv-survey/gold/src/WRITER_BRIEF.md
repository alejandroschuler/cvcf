# Brief for the writers of synthetic gold items

## Context

We build a gold set to measure how well a language-model reader applies the rubric in `../../rubric.md` to whole code repositories. The rubric asks whether code does cross-validation (CV), whether the CV is nested, whether the inner folds are aligned with the outer folds, and whether inner fits are reused across outer folds.

Each synthetic item is a small piece of realistic research code. Later, the lead inserts ("plants") it into an unrelated real repository. The reader then reads that whole repository and must find the routine. So the code must look like ordinary analysis code by a statistician or ML researcher, not like a test case.

Read `../../rubric.md` first (definitions, questions, library calls). Your rows are in `../spec_synthetic.csv` (column `writer`).

## Spec columns

- `mechanism`: what the code does. Build exactly this. If a row cannot be built as written, or the labels in the row would be false for the code, stop work on that row and report it. Do not change the row.
- `q2a_outer`, `q2b_inner`: the purpose of the outer and the inner level (rubric Q2a and Q2b). `na` means the code is not nested.
- `naming`: `fold` means normal names (`folds`, `fold_id`, `k`, ...). `alt:<word>` means use that word in place of "fold" (for example `blocks`, `block_id`). With `alt`, do not use "fold" or "cv" in your own identifiers or comments. Library names that the mechanism needs (`cv.glmnet`, `GridSearchCV`, `PredefinedSplit`) are allowed.
- `structure`: `single` = one file. `multi` = a module or `R/` file with the functions, plus a driver script that loads data and calls them. `functional` = the loops are written with `map`, `lapply`, `purrr`, `joblib.Parallel` or comprehensions, not plain `for` loops.
- `comments`: `explain` = comments that a careful author would write, which describe what the code does (including the fit sharing, if there is any). `none` = no comments, except at most one short docstring or header line that does not describe the mechanism.
- `format`: `script` (`.py` or `.R`), `notebook` (`.ipynb`), `rmd` (`.Rmd`).
- `q1` to `q4`: the labels that must be true for your planted files.
- `expected_inner_fits`, `harness_K`, `harness_L`: what the harness must confirm.
- `q5_variant`: ignore it. The lead writes the paper text.

## What to make for each item

Make the folder `gold/src/<item_code>/` with:

1. `plant/`: the files to insert, at relative paths that look natural in a research repository, for example `analysis/tuning.py`, `src/<pkgname>/selection.py`, `scripts/run_selection.py`, `R/crossfit.R`, `notebooks/model_selection.ipynb`, `analysis/nested.Rmd`. Do not use names that often exist already (`README.md`, `setup.py`, `main.py`, `utils.py`, `requirements.txt`, `DESCRIPTION`).
2. `harness.py` or `harness.R`: not planted. It imports or sources the planted routine and runs it on small simulated data (n between 200 and 2,000; under 60 seconds). It wraps the inner learner so that it counts every real fit. For a cache keyed on the data (`joblib.Memory`, `memoise`), count executions of the fitting code, not calls of the cached wrapper. It prints the counts and asserts the expected inner fit count with `harness_K` and `harness_L`. For `D` rows, assert that the default holdout is active (for example `model.n_iter_ < model.max_iter` and the attribute `validation_score_` exists). For rows with a blank `expected_inner_fits`, the harness only has to run the routine without error.
3. `run.log`: the harness output.
4. `meta.json`:

```json
{
  "item_code": "P01",
  "plant_files": ["analysis/nested_error.py"],
  "labels": {"q1": "yes", "q2": "yes", "q2a": ["test_error_variance"], "q2b": ["estimate_error"], "q3": "yes", "q4": "explicit"},
  "evidence": {"q1": ["analysis/nested_error.py:L20-L35"], "q2": ["..."], "q3": ["..."], "q4": ["..."]},
  "harness": {"K": 5, "L": 1, "expected_inner_fits": 10, "observed_inner_fits": 10, "passed": true},
  "notes": ""
}
```

Evidence paths are relative to `plant/`. Line numbers must match the planted files exactly. For a notebook, use `path:cellN` (N counts code cells from 1).

## Realism rules

- The code must not contain the words "gold", "synthetic", "rubric", "planted", "test item" or "trick", or the item code.
- Data: the driver loads data from a plausible relative path (for example `data/processed/cohort.csv`), or it simulates data as a simulation study would. The routine itself takes arrays or data frames as arguments, so that the harness can call it.
- Make the items different from each other: different learners (lasso, ridge, random forests, boosting, SVMs, GAMs, logistic regression), different data shapes, different variable names and code styles. Do not copy one item into the next with small edits.
- Use only the packages listed under "Environment".
- The code must be correct. For example, an aligned design must really use the other outer folds as the inner validation sets. A cache keyed by the ordered pair must really never hit.

## Notebooks and R Markdown

Write the code first as a `.py` or `.R` file (`notebook_source.py`, `rmd_source.R`, not planted), and test it with the harness. Then write the `.ipynb` (with `nbformat`, no outputs) or `.Rmd` with exactly the same code, split into cells or chunks.

## Environment

- Python: `/private/tmp/claude-503/-Users-aschuler-Documents-research-projects-cvcf/ec93a904-25bb-43a1-bcd5-b07d8d984f8f/scratchpad/pyenv/bin/python` has numpy, pandas, scikit-learn 1.9, scipy, joblib and nbformat. There is no xgboost or lightgbm for Python. Use scikit-learn models.
- R: run `Rscript` with `R_LIBS_USER=/private/tmp/claude-503/-Users-aschuler-Documents-research-projects-cvcf/ec93a904-25bb-43a1-bcd5-b07d8d984f8f/scratchpad/Rlib:/Users/aschuler/Library/R/arm64/4.4/library` (both folders, in this order; with the first folder only, R loads xgboost 1.7 instead of 3.1). Available: glmnet, SuperLearner, caret, mlr3, mlr3tuning, mlr3learners, paradox, targets, rsample, memoise, xgboost 3.1, mgcv, ranger, digest, purrr, rmarkdown, knitr.
- If a package is missing, do not install anything. Report it.

## Limits

- Write only inside `gold/src/<item_code>/` for your own rows.
- Put temporary files only in your item folders or in the scratchpad directory above.
- Do not read `../../../code-survey/` or `../../../lit-search/`.

## Report

Return a short table: item code, plant files, expected and observed inner fits, pass or fail, and any problem.
