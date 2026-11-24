# Slice e: Software documentation

Summary: no documentation page found that documents idea 1, 2 or 3. Closest: ddml (short-stacking, pooled stacking, fitted/splits pass-through), DoubleML tune_on_folds (K-fold cost, fresh inner folds), rsample/mlr3 (fresh inner folds), scikit-learn stacking (OOF reuse). No documentation mentions aligned inner folds.

## Query log
| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| 1 | 2026-10-29 | WebFetch | github.com/stephenbates19/nestedcv README | README only says method from paper, two vignettes; no folds or sharing text |
| 2 | 2026-10-29 | curl | raw.githubusercontent.com/stephenbates19/nestedcv man/nested_cv.Rd, man/nested_cv_helper.Rd, vignettes/highd_logistic.Rmd | help pages say "Randomly assigns folds and does one iteration"; no sharing text |
| 3 | 2026-10-29 | curl | scikit-learn: auto_examples plot_nested_cross_validation_iris, modules/cross_validation, modules/ensemble, modules/grid_search | grepped for nested, reuse, cache, cost |
| 4 | 2026-10-29 | curl | mlr3book chapter4 hyperparameter_optimization (4.3 Nested Resampling), chapter10 | cost sentence found |
| 5 | 2026-10-29 | curl | rsample reference nested_cv; stacks articles/basics; caret model-training-and-tuning, trainControl | no reuse/sharing text; caret index/indexOut found |
| 6 | 2026-10-29 | curl | tlverse sl3 reference Lrnr_sl, Lrnr_cv, CV_lrnr_sl (cv_sl URL 404); origami make_folds, cross_validate; tmle3 reference tmle3, tmle3_Update; handbook sl3, origami, tmle3 | grepped for nested, cv_fit, reuse; no statement that CV-TMLE reuses SL CV fits |
| 7 | 2026-10-29 | curl | SuperLearner CV.SuperLearner (rdrr.io) | innerCvControl docs |
| 8 | 2026-10-29 | curl | docs.doubleml.org guide/learners.html (tuning), guide/resampling.html; docs.doubleml.org/r articles/learners | tune_on_folds paragraph |
| 9 | 2026-10-29 | curl+pdftotext | arXiv 2402.04674 Bach et al. 2024 | K-times sentence found |
| 10 | 2026-10-29 | curl | pywhy.org EconML econml.dml.DML, spec/model_selection | model_y auto, cv, mc_iters text |
| 11 | 2026-10-29 | curl | thomaswiemann.com/ddml: index, articles/stacking, stacking_diagnostics, repeated_resampling, reference/ddml_plm | short-stacking cost text, fitted/splits args |
| 12 | 2026-10-29 | curl | github.com/aahrens1/ddml README; ddml.sthlp (404 on main) | README thin; no Stata help text retrieved |
| 13 | 2026-10-29 | curl+pdftotext | arXiv 2401.01645 Ahrens et al. 2024 Model Averaging and DML | cost K x V x J text |
| 14 | 2026-10-29 | curl | cran nestedcv (Lewis et al.) vignette | inner fold description |

## Sources

### scikit-learn nested vs non-nested example
- Citation: scikit-learn docs, "Nested versus non-nested cross-validation" example
- Link: https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/sklearn_nested_iris.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Example text and code, "inner_cv = KFold(n_splits=4, shuffle=True, random_state=i)"
- Grep string: In the inner loop (here executed by
- How the inner folds are formed: fresh random inner folds (independent KFold object, GridSearchCV draws splits on each outer training set)
- Notes: No mention of reuse, caching or fit counts. Also checked modules/cross_validation, modules/grid_search (only link to the example), Pipeline memory (not in docs fetched as relevant).

### mlr3 book, Nested Resampling
- Citation: Becker et al., Applied ML with mlr3 (mlr3book), ch. 4.3 "Nested Resampling"
- Link: https://mlr3book.mlr-org.com/chapters/chapter4/hyperparameter_optimization.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/mlr3_hpo.html
- Ideas touched: none (cost count only)
- Proposed verdict: not relevant
- Evidence: Callout "Nested Resampling and Parallelization": 3 outer x 4 inner x 5^2 grid = 300 iterations; "Nested resampling is computationally expensive"
- Grep string: Nested resampling is computationally expensive, three outer folds
- How the inner folds are formed: fresh random inner folds ("instantiate four-fold CV" inside each outer training set)
- Notes: Counts fits as outer x inner x grid, no sharing or reuse. AutoTuner stores models only for inspection.

### rsample nested_cv
- Citation: rsample 1.3.2 reference, nested_cv()
- Link: https://rsample.tidymodels.org/reference/nested_cv.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/rsample_nested.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: "conduct further resamples within each split"
- Grep string: conduct further resamples within each split
- How the inner folds are formed: fresh random inner folds (user-specified inside expression on each outer analysis set)
- Notes: Inner resamples are stored in column inner_resamples. No reuse or cost text.

### caret trainControl and training docs
- Citation: caret book, "Model training and tuning"; trainControl help
- Link: https://topepo.github.io/caret/model-training-and-tuning.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/caret_train.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: "index and indexOut: optional lists with elements for each resampling iteration."
- Grep string: index and indexOut : optional lists with elements
- How the inner folds are formed: user-choosable (index/indexOut), but no nested scheme documented
- Notes: No nested resampling section found on the page. A user could supply aligned folds, the docs do not say so.

### sl3 Lrnr_sl (cv_control)
- Citation: sl3 reference, Lrnr_sl
- Link: https://tlverse.org/sl3/reference/Lrnr_sl.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/sl3_lrnr_sl.html
- Ideas touched: none (nested scheme, no sharing)
- Proposed verdict: not relevant
- Evidence: "Intended for use in a nested cross-validation scheme, such as cross-validated super learner"
- Grep string: Intended for use in a nested cross-validation scheme
- How the inner folds are formed: user-choosable via cv_control; default fresh folds drawn inside the task given to the SL
- Notes: Also checked CV_lrnr_sl ("Estimates cross-validated risk of the Super Learner", no more text), Lrnr_cv, origami make_folds and cross_validate, handbook sl3 (full fit vs cv_fit; "akin to running cross-validated SL for each eSL" cost remark), handbook tmle3 (cvtmle flag in tmle3_Update: "use CV-likelihood values"). None says CV-TMLE reuses the SL's cross-validated fits, none says folds are aligned.

### SuperLearner CV.SuperLearner
- Citation: SuperLearner R package help, CV.SuperLearner
- Link: https://rdrr.io/cran/SuperLearner/man/CV.SuperLearner.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/sl_cvsl.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: "innerCvControl ... should have V elements in the list, each a valid cvControl list"
- Grep string: should have V elements in the list, each a valid cvControl
- How the inner folds are formed: user-choosable per outer fold (innerCvControl list of V cvControl lists); default fresh within each outer training set
- Notes: Inner splits are formed independently, so no sharing.

### DoubleML user guide, hyperparameter tuning
- Citation: DoubleML docs 7.1.3 Hyperparameter tuning
- Link: https://docs.doubleml.org/stable/guide/learners.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/dml_tune.html
- Ideas touched: none (nested scheme, no sharing)
- Proposed verdict: not relevant
- Evidence: "each of the two folds would be split up into 5 subfolds"
- Grep string: would assign the tuning resampling scheme rsmp_tune to each fold
- How the inner folds are formed: fresh random inner folds (subfolds from a new split)
- Notes: Also notes with tune_on_folds=FALSE the CV splits are "a random split of the whole sample". Docs also describe external predictions (nested dict of predictions), a related reuse feature without cost counts. No cost statement in the guide.

### Bach et al. 2024, hyperparameter tuning for DML
- Citation: Bach, Schacht, Kurz, Chernozhukov, Spindler, 2024, Hyperparameter Tuning for Causal Inference with Double Machine Learning: A Simulation Study (PMLR / arXiv 2402.04674)
- Link: https://arxiv.org/abs/2402.04674
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/bach2024_tuning.pdf
- Ideas touched: none (confirms K-factor cost)
- Proposed verdict: not relevant
- Evidence: Section 3, "On folds ... This approach takes K-times the calculation power"
- Grep string: takes K-times the calculation power of the other two
- How the inner folds are formed: fresh random inner folds ("directly on the same partition (or fold)" language refers to tuning within each cross-fitting fold's training set; inner splits not aligned)
- Notes: Confirms the unverified secondary summary (factor K). No sharing.

### EconML DML docs and Model Selection page
- Citation: EconML docs, econml.dml.DML and "Model Selection" user guide page
- Link: https://www.pywhy.org/EconML/spec/model_selection.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/econml_modelsel.html and /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/econml_DML.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: "this will be done once and then the selected hyperparameters will be used when cross-fitting on each fold"
- Grep string: selected hyperparameters will be used when cross-fitting
- How the inner folds are formed: n/a (selection by CV class such as LassoCV done once, not per outer fold); mc_iters reruns cross-fitting to reduce nuisance variance
- Notes: EconML tunes once on full sample, not nested. mc_iters is repeated cross-fitting. No nested CV statement.

### ddml R package, vignette "Computational Benefits of Short-Stacking"
- Citation: Wiemann et al., ddml R package, vignette stacking
- Link: https://thomaswiemann.com/ddml/articles/stacking.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/ddml_stacking.html
- Ideas touched: related to 1 (drops the inner loop)
- Proposed verdict: mentions a related idea
- Evidence: "short-stacking directly uses the out-of-sample predictions arising in the cross-fitting step"
- Grep string: short-stacking directly uses the out-of-sample predictions
- How the inner folds are formed: stacking uses cv_folds fresh inner folds per cross-fitting fold; short-stacking has no inner folds
- Notes: Documents cost saving by dropping the inner loop, not by sharing fits across aligned folds. Reference page ddml_plm adds args fitted and splits: "base learners are not re-fitted; only ensemble weights are recomputed", and save_crossval stores the inner CV residuals (reuse across ensemble types, not across loops). The repeated_resampling vignette is repeated cross-fitting. Stata ddml help text was not retrievable.

### Ahrens, Hansen, Schaffer, Wiemann 2024 (DDML stacking paper)
- Citation: Ahrens, Hansen, Schaffer, Wiemann, 2024, Model Averaging and Double Machine Learning, arXiv 2401.01645
- Link: https://arxiv.org/abs/2401.01645
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/ahrens2024_modelavg.pdf
- Ideas touched: related to 1 (cost counting)
- Proposed verdict: mentions a related idea
- Evidence: Section 3, "DDML with stacking heuristically has a computational cost proportional to K x V x J"
- Grep string: computational cost proportional to K × V × J
- How the inner folds are formed: stacking, fresh inner V-fold CV inside each cross-fitting training set; pooled stacking: "computational costs are approximately the same as for DDML with conventional stacking"; short-stacking costs K x J
- Notes: Counts ordered inner fits as K x V (no pair sharing). Short-stacking reuses cross-fit predictions for weights. A paper, not package docs; included because the ddml docs cite it.

### R nestedcv by Bates (README and help pages)
- Citation: Bates, nestedcv R package, README, man/nested_cv.Rd, man/nested_cv_helper.Rd, vignette highd_logistic
- Link: https://github.com/stephenbates19/nestedcv
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/bates_nested_cv.Rd, /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/bates_nested_cv_helper.Rd, /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/bates_highd_logistic.Rmd
- Ideas touched: none in documentation
- Proposed verdict: not relevant
- Evidence: nested_cv_helper help: "Randomly assigns folds and does one iteration of nested cross-validation."
- Grep string: Randomly assigns folds and does one iteration
- How the inner folds are formed: not stated in docs (the paper and code use aligned folds)
- Notes: The README and help pages do not say the pair fits are shared. The documentation does not mention sharing, caching or fit counts. Sharing exists in code only (per brief).

### R nestedcv by Lewis et al. (CRAN)
- Citation: Lewis et al. 2023, nestedcv, Bioinformatics Advances; CRAN vignette
- Link: https://cran.r-project.org/web/packages/nestedcv/vignettes/nestedcv.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/e/nestedcv_cran.html
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: "nestedcv partitions the dataset into outer and inner folds (default 10 x 10 folds)."
- Grep string: partitions the dataset into outer and inner folds
- How the inner folds are formed: fresh random inner folds (inner CV run on each outer training set)
- Notes: Vignette says "Repeated nested CV is computationally intensive" and recommends parallelisation. No reuse or sharing. The Bioinformatics Advances paper text was not fetched.

## PDFs needed
- None required for this slice. Not retrieved: Stata ddml help file (ddml.sthlp, 404 at main), tmle3 reference for cv_sl (404).

## Leads for other slices
- The tlverse CV-TMLE code path (tmle3 Targeted_Likelihood with cvtmle, cv_fit of the SL) may share folds in code; docs do not say so. Code slice should check.
- DoubleML external predictions (set_sample_splitting, external_predictions) and ddml fitted/splits pass-through are code-level reuse features.
- Van der Laan and Dudoit / Zheng and van der Laan CV-TMLE papers are better places to look for CV-SL inside CV-TMLE statements.
