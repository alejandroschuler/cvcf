# Rubric: nested cross-validation and fit reuse in code

Version 1, 2026-11-23. This rubric is fixed before the gold set run. Changes after that go in the section "Changes" at the end, with a date and a reason.

This survey is separate from the October 2026 surveys in `../code-survey/` and `../lit-search/`. It uses its own rubric, frame and gold set.

## Unit

One unit is one repository at one commit. The reader sees every kept code file of the unit (the file filter is in `protocol.md`, section 4). The reader reads code. The reader does not run it.

## Definitions

- **Outer folds.** The code splits the data into K disjoint folds I_1, ..., I_K. For outer fold v, it fits on the data without I_v and evaluates or predicts on I_v.
- **Inner level.** Inside the training set of outer fold v, the code holds out more data to choose or estimate something.
- **Aligned.** Each inner validation set is one of the other outer folds I_j, j ≠ v.
- **Partially aligned.** Each inner validation set is a union of outer folds.
- **Reuse.** One inner fit is made once and used for more than one outer fold. With aligned folds, the inner fit for (v, j) and the inner fit for (j, v) train on the same rows, so one fit can serve both.

## Questions

Answer every question with one of the listed values. Cite the evidence for every answer other than "no", "na" or "no paper", as `path:Lstart-Lend` (for a notebook, `path:cellN`). If a unit has more than one CV routine, answer "yes" if any routine qualifies, and give the purposes of all nested routines. A routine counts even if it is in one file that seems apart from the rest of the repository.

### Q1. Cross-validation

Does the code split the data into folds, fit on some folds, and evaluate or predict on the held-out fold?

- Count cross-fitting (sample splitting with role swap).
- Count CV that a library call runs internally. See the list in the section "Library calls".
- Do not count one train/test split without role swap, the bootstrap, or out-of-bag estimates.

Values: `yes`, `no`, `unclear`.

### Q2. Nested

Inside the training set of each outer fold, does the code hold out data to choose or estimate something? Count:

- a second level of resampling (its own loop, or a library call that runs CV internally);
- a single inner holdout, for example early stopping on a validation set that the code makes or passes in;
- a holdout that a learner makes by itself through its defaults (for example `HistGradientBoostingRegressor` with `early_stopping="auto"` on more than 10,000 rows).

Values: `yes`, `yes_default_holdout_only` (the only inner level is a default holdout of a learner), `no`, `unclear`, `na` (Q1 is not `yes`).

### Q2a. What the outer level does

Only if Q2 is `yes` or `yes_default_holdout_only`. Choose all that apply:

- `test_error`: estimate the test error or the generalization error;
- `test_error_variance`: estimate the variance of the test error estimate, or a confidence interval for it. Reporting only the spread of the fold scores (for example their standard deviation) is not `test_error_variance`;
- `crossfit_estimator`: cross-fit an estimator of a target parameter (DML, AIPW, TMLE, a DR-learner, a variable importance measure), including the variance from its influence function;
- `compare_learners`: compare or select learners;
- `other`: describe in `q2a_other`.

### Q2b. What the inner level does

Only if Q2 is `yes` or `yes_default_holdout_only`. Choose all that apply:

- `tune`: choose hyperparameters or a learner (early stopping counts here);
- `ensemble_weights`: fit ensemble or stacking weights;
- `estimate_error`: estimate the error or its variance at fixed settings (as in nested CV for the variance of the CV estimate);
- `second_stage_nuisance`: fit nuisance functions for a second-stage estimator (for example pseudo-outcomes for a DR-learner);
- `other`: describe in `q2b_other`.

### Q3. Aligned

How does the code make the inner validation sets?

- `yes`: each inner validation set is one of the other outer folds (all K−1 of them, or a single one as a holdout);
- `partial`: each inner validation set is a union of outer folds;
- `no`: the code (or the library) makes a new split inside each outer training set;
- `unclear`;
- `na`: Q2 is `no` or `na`.

Cite the lines that make the inner validation sets. Inner folds that come from the same random seed but are drawn again inside each training set are `no`.

### Q4. Reuse

Is any inner fit made once and used for more than one outer fold? Answer this even if Q3 is `no`.

- `explicit`: a loop over pairs of folds, a precomputed table of pair fits, or a cache keyed by the held-out folds (in any order-free form, such as a sorted pair or a set);
- `implicit`: a general cache keyed on the data or on the arguments (for example `memoise`, `joblib.Memory`, `targets`) that returns an earlier fit for a later outer fold;
- `no`: no inner fit is used for more than one outer fold. A cache that can never return an earlier inner fit for a different outer fold is `no` (for example a cache keyed by the ordered pair (v, j)). Reuse of a fit inside one outer fold only (warm starts, a regularization path) is `no`;
- `unclear`;
- `na`: Q2 is `no` or `na`.

### Q5. Paper

Only if Q4 is `explicit` or `implicit`, and only in the adjudication step (section 6 of `protocol.md`). The adjudicator reads the paper that the unit belongs to, with its appendix and supplement.

Does the paper mention the reuse?

- `states_reuse`: the text, an algorithm box or a figure says that one fit serves more than one fold, or that fits are shared, cached or reused;
- `cost_only`: the paper gives a fit count, a run time or a saving that comes from the reuse, but it does not say that fits are reused;
- `no`: neither. A statement that two folds are held out at a time is not enough;
- `no_paper`: the unit has no paper.

Quote the passage and give the page or the section.

Examples (invented, for calibration only):

- "For each unordered pair of folds we fit the learner once and use it to predict on both folds." → `states_reuse`.
- "The procedure needs LK(K−1)/2 + K model fits in total." → `cost_only`.
- "The inner loop holds out two folds at a time." → `no`.

## Library calls

These calls run CV or a holdout internally. The list is not complete. Use the documentation that you know for other calls.

| Language | Call | Inner level |
|---|---|---|
| Python | `GridSearchCV`, `RandomizedSearchCV`, `HalvingGridSearchCV`, `cross_val_score`, `cross_validate`, `cross_val_predict` | CV with `cv` folds |
| Python | `LassoCV`, `ElasticNetCV`, `RidgeCV`, `LogisticRegressionCV`, `LassoLarsCV` | CV over the penalty |
| Python | `StackingRegressor`, `StackingClassifier` | CV for the stacking weights |
| Python | DoubleML `tune(...)`, EconML model selection with `cv` | CV for nuisance tuning |
| Python | `xgboost.cv`, `lightgbm.cv`, early stopping with `eval_set` | CV or a holdout |
| Python | `SVC(probability=True)`, `CalibratedClassifierCV` | internal CV for probability calibration |
| Python | `HistGradientBoosting*` (`early_stopping="auto"`, above 10,000 rows), `MLP*`, `SGD*`, `GradientBoosting*` with `early_stopping=True`, `n_iter_no_change` or `validation_fraction` | a holdout (a default holdout only for `HistGradientBoosting*` with `"auto"`) |
| R | `cv.glmnet`, `cv.ncvreg`, `cv.biglasso` | CV over the penalty (`foldid` sets the folds) |
| R | `SuperLearner`, `CV.SuperLearner`, `sl3` stacks, `origami` | CV (`validRows`, `folds`) |
| R | `caret::train` (default: bootstrap; `trainControl(index, indexOut)` sets the splits) | resampling |
| R | mlr3 `AutoTuner`, `tune()`, `resample()` | resampling (`rsmp("custom")` sets the splits) |
| R | tidymodels `tune_grid`, `fit_resamples`, rsample `vfold_cv`, `nested_cv`, `manual_rset` | resampling |
| R | `xgb.cv`, `xgb.train` with `early_stopping_rounds` and a watchlist, `lgb.cv` | CV or a holdout |
| R | DoubleML `tune(tune_on_folds = TRUE)`, ddml stacking | CV for nuisance tuning |
| R | `nestedcv::nested_cv` from Bates et al. (GitHub `stephenbates19/nestedcv`; not the CRAN package `nestedcv` with `nestcv.*` functions) | aligned nested CV that fits each pair of folds once: Q3 `yes`, Q4 `explicit` |
| R | e1071 `svm(..., probability = TRUE)` (also `tune.svm`, `tune`) | libsvm's internal 5-fold CV for probability calibration (or CV over a grid) |

Not CV: information criteria (AIC, BIC, `LassoLarsIC`), GCV and REML in `mgcv`, out-of-bag estimates, plug-in penalties (`hdm::rlasso`).

## Output format

The reader returns one JSON object per unit:

```json
{
  "q1_cv": "yes | no | unclear",
  "q1_evidence": ["path:L10-L42"],
  "q2_nested": "yes | yes_default_holdout_only | no | unclear | na",
  "q2_evidence": [],
  "q2a_outer": ["test_error"],
  "q2a_other": "",
  "q2b_inner": ["tune"],
  "q2b_other": "",
  "q3_aligned": "yes | partial | no | unclear | na",
  "q3_evidence": [],
  "q4_reuse": "explicit | implicit | no | unclear | na",
  "q4_evidence": [],
  "notes": "at most three sentences"
}
```

The adjudicator adds `q5_paper`, `q5_quote` and `q5_location` for units with reuse.

## Summary classes for the report

| Class | Rule |
|---|---|
| A. No CV | Q1 `no` |
| B. CV, not nested | Q1 `yes`, Q2 `no` |
| C. Nested through a default holdout only | Q2 `yes_default_holdout_only` |
| D. Nested, not aligned | Q2 `yes`, Q3 `no` |
| E. Aligned or partially aligned, no reuse | Q3 `yes` or `partial`, Q4 `no` |
| F. Reuse | Q4 `explicit` or `implicit` |

A unit with any `unclear` answer that decides its class goes to adjudication.

## Changes

2026-11-23, during the construction of the gold set (before any reader run):

- Library table: added `SVC(probability=True)` and `CalibratedClassifierCV` (Python), e1071 `svm(..., probability = TRUE)`, `tune.svm` and `tune` (R), because they run CV internally; and `nestedcv::nested_cv` from Bates et al., which reuses fits inside the package. Reason: blind checks of gold items found these cases. The real-item labellers LA1, LA2, LB1 and LB2 worked with the earlier table; the lead rechecked the four real items with such calls (S2, RC3, RN2, X5), and no label changed.
- Q5 now points to section 6 of `protocol.md` (the protocol's sections were renumbered).

2026-11-23, after the first dev run of the reader (`gold/reads/dev1`), before any test read. This is the one wording change that `reader/README.md` allows:

- General rule of the questions: a routine counts even if it is in one file that seems apart from the rest of the repository. Reason: at effort `low` and `medium`, many reads found the only CV routine of a unit and still answered Q1 `no`, because the rest of the repository has no CV.
- Q2a: reporting only the spread of the fold scores is not `test_error_variance`. Reason: most Q2a errors added this purpose for code that only prints the standard deviation of the fold scores. The gold labels already followed this reading; no label changes.
