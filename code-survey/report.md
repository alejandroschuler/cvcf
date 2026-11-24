# Report: aligned-fold fit sharing in public cross-fitting code

Survey date: 2026-10-29. GitHub searches ran from 2026-10-29 16:44 to 22:01 PDT. The protocol is in `protocol.md`. Every hit and exclusion is in `search_log.csv`, every query is in `query_log.csv`, and every in-scope unit is in `coded_units.csv`.

## 1. Main result

The random samples contain no fit sharing (class 6). The upper bound of the 95% interval is 8.2% for packages and 18.4% for repositories, among units that tune inside cross-fitting.

Aligned inner folds without sharing (class 5) occur in 2 packages: AIPW and tidyhte. Both refit every inner fit for every outer fold.

The enriched search found 1 repository with fit sharing: h7nian/RoCE. Its inner level is a nested calibration step, not a hyperparameter grid (section 4).

## 2. Shares

Wilson score 95% intervals. "Tune inside" means classes 4 to 6. No unit has class U.

| Stratum | In scope (n) | Tune inside (n) | Class 6 / tune inside | Class 6 / all in scope | Classes 5–6 / tune inside | Classes 5–6 / all in scope |
|---|---|---|---|---|---|---|
| A: packages (census) | 83 | 43 | 0/43 = 0.0% (0.0–8.2) | 0/83 = 0.0% (0.0–4.4) | 2/43 = 4.7% (1.3–15.5) | 2/83 = 2.4% (0.7–8.4) |
| B: repositories (random sample) | 35 | 17 | 0/17 = 0.0% (0.0–18.4) | 0/35 = 0.0% (0.0–9.9) | 0/17 = 0.0% (0.0–18.4) | 0/35 = 0.0% (0.0–9.9) |

Stratum A is a census of the frame, not a sample. The interval for A describes the uncertainty for a wider population of packages like these, not sampling error inside the frame.

Sensitivity check: a coder or the lead marked 8 A units and 4 B units as "borderline scope". Without them, A has 0/39 class 6 (0.0–9.0) and 2/39 classes 5–6 (5.1%, 1.4–16.9). B has 0/16 (0.0–19.4). The conclusions do not change.

### Class distribution

| Class | A (packages) | B (repositories) | Enriched (not in the estimate) |
|---|---|---|---|
| 1. No resampling-based tuning | 28 | 17 | 5 |
| 2. Full-sample tuning, then cross-fit | 6 | 0 | 2 |
| 3. Leaky single-level CV | 6 | 1 | 4 |
| 4. Nested, independent inner folds | 41 | 17 | 18 |
| 5. Nested, aligned, no sharing | 2 | 0 | 0 |
| 6. Nested, aligned, sharing | 0 | 0 | 1 |
| Total in scope | 83 | 35 | 30 |

By language: A has 50 R and 33 Python units; B has 13 R and 22 Python units. Both class 5 packages are R packages that use the `validRows` argument of SuperLearner.

The class follows the max rule (the highest class among the paths that the code implements). With default settings, 47 of the 83 packages run class 1, 3 run class 2, 8 run class 3, 22 run class 4 and 2 run class 5 (`default_class` column; one is blank).

## 3. Class 5 and class 6 units

| Unit | Class | Code | Evidence |
|---|---|---|---|
| A-050 AIPW (R, CRAN 0.6.9.3) | 5 | For outer fold i, with `k_split` ≥ 3 (default 10), SuperLearner gets `cvControl = list(V = k_split - 1, validRows = .new_cv_index(i, ...))`. The helper maps the other outer folds to row blocks of the training set. Every outer fold refits its own inner fits. | https://github.com/cran/AIPW/blob/0b4430a23a77c1a2baeb866df6c5dae49c04b3d0/R/AIPW.R#L303-L307 and https://github.com/cran/AIPW/blob/0b4430a23a77c1a2baeb866df6c5dae49c04b3d0/R/AIPW.R#L568-L578 |
| A-146 tidyhte (R, CRAN) | 5 | `SL_cv_control()` builds `validRows` from the outer `.split_id` of the training rows. The nuisance fit for each split uses it, so the inner folds are the other outer folds. There is no reuse across outer folds. | https://github.com/cran/tidyhte/blob/989cc2a8d6c557dc0738bfb0bbde7b3f332c3a5d/R/data-utils.R#L115-L118 |
| EN-038 h7nian/RoCE (R, GitHub; enriched search) | 6 | Federated AIPW. The fit cache is created before the outer loop (line 1246). For outer fold k1 the calibration folds are the other outer folds (line 1265). Each calibration fit trains on all folds except {k1, k2} (calibration_adapters.R lines 26–27). The cache key sorts the training folds, so the fit made under k1 is reused under k2. | https://github.com/h7nian/RoCE/blob/8db2c663ef598617817a2549daab457ac785e1ea/R/calibration_adapters.R#L26-L37, https://github.com/h7nian/RoCE/blob/8db2c663ef598617817a2549daab457ac785e1ea/R/nuisance_training.R#L126-L138, https://github.com/h7nian/RoCE/blob/8db2c663ef598617817a2549daab457ac785e1ea/R/nuisance_training.R#L235-L239, https://github.com/h7nian/RoCE/blob/8db2c663ef598617817a2549daab457ac785e1ea/R/cross_fitting_algorithms.R#L1246-L1265 |

The lead read the code for all three units. The second coder also coded AIPW and tidyhte as class 5 independently.

The RoCE code is class 6 only under a broad reading of "tuning". The aligned inner level fits calibration quantities on the inner held-out folds, like stacking weights. Each pair fit also runs an internal lambda CV. The cache reuses a fit only when its inputs are identical, which is true on the default path.

### Related pair sharing outside tuning

Two more units fit each unordered pair of folds once and use the fit for both folds. The inner level is not tuning in either one, so the rubric does not count them as class 6.

- EN-052 ohines/tevims, `algorithm_2`: `combn(fold_list, 2)` fits the pseudo-outcome nuisances for a second-stage DR-learner once per pair. Evidence: https://github.com/ohines/tevims/blob/f8ccce92f998f9e073050a0eed78818b9a85939d/R/algorithms.R#L170-L186. Rubric class 4, because the inner SuperLearner uses random folds.
- EN-008 Sparkling-Flames/3D_Manhattan_label: `itertools.combinations` builds one double-excluded fit per pair for features in a prediction pipeline. Evidence: https://github.com/Sparkling-Flames/3D_Manhattan_label/blob/13a7861334749805a86dc19e9ea79fcaa71020c0/research/workers/pro_personnel_v2_archive_20261019/work_v2_20261019/profiles/build_nested_features.py#L41-L49. Out of scope (`E-notCF`).

The same idea appears in nested cross-fitting for second-stage learners, not only in nested CV.

## 4. Findings about well-known packages

- **tmle (R).** With `cvQinit = TRUE`, the full-sample SuperLearner fixes the ensemble weights on its own random folds. A separate split then refits the kept learners on each training set ([tmle.R L1253–L1295](https://github.com/cran/tmle/blob/f8d88a07a3d25c96688221b384043eef7a31fe68/R/tmle.R#L1253-L1295)). The weight tuning is class 2, not class 3 as the task's rubric example said. The default Q library contains `SL.glmnet`, which runs `cv.glmnet` in each training set, so the max-rule class is 4.
- **EconML.** `_OrthoLearner` model selection runs CV on the full sample with the outer cross-fit folds as the CV folds, then refits each fold. This is class 3 (`default_class` 3). OrthoForest refits `LassoCV` on each half, which gives the max-rule class 4. The CV fits in the model-selection step train on exactly the outer training sets, so they could serve as the cross-fit fits. The code refits instead.
- **DoubleML (R and Python).** `tune(tune_on_folds = TRUE)` draws a new random split inside each outer training set (class 4). `tune_on_folds = FALSE`, the default, and the Optuna `tune_ml_models` both tune on the full sample (class 2). Plain `fit()` does no tuning.
- **ddml (R).** Standard stacking uses random inner folds in each training set (class 4). Short-stacking uses the cross-fitted predictions to fit the stacking weights (class 3).
- **vimp.** `CV.SuperLearner` gets the outer folds as `validRows`, but `innerCvControl` uses random folds (class 4). The same is true of B-072, which builds its own folds and uses `CV.SuperLearner` as its cross-fit engine. Per-fold `validRows` in `innerCvControl` would give class 5 in both.
- **tmle3, hte3 and dowhy.** One fold split gives both the stack selection and the out-of-fold predictions (class 3).
- **xnie/rlearner (enriched).** `cvboost` uses the out-of-fold predictions of the same `xgb.cv` split that picks the hyperparameters, and `rlasso` uses `fit.preval` from `cv.glmnet(keep = TRUE)` (class 3).
- **grf.** Out-of-bag predictions are not K-fold cross-fitting, so grf is out of scope.

## 5. Package calls in stratum B

Of the 200 sampled repositories, 18 only call a package (`E-caller`). One of these (scde) is not cross-fitting. The other 17 call DoubleML (8), EconML (7, one with DoubleML too), ddml (1) and lmtp (1). The behaviour belongs to the package, but the learners come from the caller:

- 13 pass learners with fixed settings (random forests, boosting, ridge).
- 2 tune the learners on the full sample before the call (B-151 with `GridSearchCV`; B-066 in one script with mlr3tuning).
- 2 use the package's stacking (B-015: an sl3 stack in lmtp; B-127: ddml short-stacking).

## 6. Search and screening counts

**Stratum A frame (168 entries).**
- 105 CRAN packages matched the regular expression, out of 25,614.
- PyPI web search returned a JavaScript challenge, so I used the simple-index route only (as the protocol says). Of 926,701 names, 511 matched the name filter, 15 had no metadata, and 44 matched the description filter.
- The seed list added 14 packages that the two sources did not find.
- Stratum B searches found 5 more packages (rule A4): WaverideR, factorEx, personalized, personalized2part and causalDT.
- The automatic step 1 excluded 50 entries. The lead read the context of the 26 whose only matches were `split()`, `strsplit()` or tree splits.
- Coders screened 113 packages and the lead screened 5. In scope: 83. Excluded by hand: 35 (`E-notCF` 28, `E-caller` 3, `E-offtopic` 2, `E-lang` 1, `E-dup` 1).

**Stratum B.**
- 33 queries plus 24 size-split parts gave 28,495 hits in 9,220 repositories. The API reported no errors and no incomplete results.
- Before sampling I removed 73 CRAN mirrors and 48 source repositories of stratum A packages. The pool held 9,099 repositories.
- I screened the first 200 in a random order (seed 20261029). 18 had only files that are byte-identical to files in an earlier-ranked repository (`E-dup`), so they were not screened by hand.
- Results of the 200: 35 in scope, `E-offtopic` 74, `E-notCF` 35, `E-caller` 18, `E-dup` 18, `E-vendored` 16, `E-text` 3, `E-pkgsource` 1. The protocol needed 30 in scope, so no extension block was necessary.
- Most off-topic hits came from the terms `crossfit` and `cross fit`: CrossFit fitness code, "across fitted values" in prose, and committed copies of the scikit-learn `TargetEncoder`, which uses the phrase "cross fitting".

**Truncation.** 22 of the 57 code and repository queries (counting size-split parts) reached the cap of 1,000 results. The largest was `crossfit language:Python` (16,800 reported). Truncated queries return GitHub's best-match subset, not a random subset. The full list is in `query_log.csv` (column `truncated`).

**Enriched search.** 24 queries gave 98 hits in 64 repositories, none of them in the random sample. 30 were in scope.

## 7. Double coding

A second agent (Opus) coded a random subset without the first codes. Primary coders were Sonnet agents.

| Subset | Units | Agreement | Cohen's kappa |
|---|---|---|---|
| A, in-scope units | 20 of 83 (24%) | class 20/20 | 1.00 |
| B, in-scope units | 9 of 35 (26%) | scope and class 9/9 | |
| B, excluded repositories | 15 of 147 coder exclusions (10%) | scope 15/15; exclusion code 15/15 | |
| B, combined (out of scope as a category) | 24 | 24/24 | 1.00 |

The A subset was drawn when 79 units were in scope. The 4 in-scope A4 packages that the lead found later were not in the draw. `default_class` agreed for 19 of 20 A units. The difference was tidyhte: its default library has one learner, so nothing is selected, but the aligned folds are still built.

The lead adjudicated after primary coding:
- A-046 tsdml, 5 → 4. The tuning holdout is a block taken by position from a one-sided auxiliary sample, not built from fold ids, and sharing is not possible.
- A-036 metacausal → `E-dup`, because it is the earlier name of xcausal (A-047).
- The other adjudications added notes only. They are in the `adjudication` column.

Agreement was perfect, but the test is weak. The subsets held few hard cases (2 class 5 units, no class 6). The hardest judgement calls (scope edges, tsdml, tmle, RoCE) were made by the lead and were not double-coded.

## 8. Limitations

1. **Search coverage.** The GitHub REST code search reads only default branches and files under 384 KB, returns at most 1,000 results per query, and reports approximate totals. The truncated queries return a best-match subset. Code that cross-fits without the words "cross-fit" or "crossfit" (for example "sample splitting" or plain K-fold loops) is found only through README matches.
2. **Package frame.** PyPI coverage depends on a name filter and the seed list, because the PyPI web search blocked automated access. CRAN coverage depends on the Title and Description text. GitHub-only R packages enter only through the seed list or stratum B (bslim, MoCo, vibr, DRIVE and hte3 are in B for this reason).
3. **Precision.** Stratum B has only 17 units that tune inside cross-fitting, so its upper bound is 18.4%. Packages and repositories count once each, whatever their use. Most callers use DoubleML and EconML, whose default paths are class 1 to 3, so a usage-weighted share would differ.
4. **Detection of sharing.** Coders looked for loops over pairs, pair-keyed caches and inner fold arguments built from outer fold ids. A general memoization layer (for example a cache keyed by a data hash) can be missed. The enriched search looked for these patterns directly and found one case.
5. **Max rule.** A unit is class 4 if any built-in path tunes inside the folds, even when its default does not.
6. **Rubric reading.** RoCE is class 6 only if nested calibration counts as tuning. The tmle example in the task's rubric (class 3) does not match the code (class 2 for the weights). I coded from the code.
7. **Snapshot.** Code changes over time. All class 5 and 6 permalinks pin a commit SHA. Five class 1–3 units are PyPI-only packages with no GitHub repository, so their evidence cites a path in the PyPI sdist (A-006, A-012, A-014, A-037, A-041).
8. **Coders.** All coders are language-model agents that read code and did not run it. Classes that depend on runtime behaviour (for example which learners a user passes) follow the code that the repository contains.
9. **Scope.** R and Python only. Stata (for example the Stata version of ddml) and Julia code are out of scope.

## 9. Deviations from the protocol

These are listed with reasons in `protocol.md`, section "Deviations". In short:
- PyPI A2a was blocked, so I used A2b only (the protocol allowed for this).
- Rule A4 was also applied to the enriched search.
- A renamed package was coded `E-dup`.
- Byte-identical repositories got `E-dup` automatically before screening.
- The B exclusion check sampled coder exclusions only.
- The lead coded the 5 A4 packages.

## 10. Files

- `protocol.md`: the protocol, with deviations.
- `query_log.csv`: 85 rows, one per query or source, with counts and truncation flags.
- `search_log.csv`: 29,228 rows: every GitHub hit (with screening outcome for the sampled repositories), every stratum A frame entry and every PyPI name hit.
- `coded_units.csv`: 148 rows: 83 stratum A units, 35 stratum B units and 30 enriched units (`sample` column), with class, evidence permalink, coder, notes, second-coder class and adjudication.
