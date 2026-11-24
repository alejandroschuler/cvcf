# Protocol: survey of public code for aligned-fold fit sharing in cross-fitting

Protocol date: 2026-10-29. I wrote this file before I ran any search. Changes after the first search go in the section "Deviations" at the end, with a date and a reason.

## 1. Question and estimand

Some code estimates a target parameter with cross-fitted nuisance functions. Some of that code also tunes the nuisance learners by cross-validation (CV). We want to know how often this code uses aligned-fold fit sharing.

Definitions:

- There are K outer folds I_1, ..., I_K. For outer fold v, the nuisance trains on all data except I_v.
- Tuning: the code chooses hyperparameters (a grid of L values) or ensemble weights (a Super Learner library of L learners) by a resampling method, for example CV.
- Aligned inner folds: the inner CV for outer fold v uses the other outer folds I_j, j ≠ v, as its inner folds.
- Fit sharing: with aligned folds, the inner fit for (v, j) and the inner fit for (j, v) train on the same set. Code that fits each unordered pair once and uses the fit for both folds needs L·K(K−1)/2 tuning fits, not L·K(K−1).

Estimands, for each stratum separately:

- Primary: the share of class 6 units among the units that tune inside cross-fitting (classes 4, 5 and 6).
- Secondary: the share of class 6 units among all in-scope units (classes 1 to 6).
- Also reported: the share of classes 5 or 6 (aligned folds, with or without sharing) on the same two denominators.

Intervals: Wilson score 95% intervals. Units with class U (undetermined) are not in the denominators. The report gives their count.

## 2. Rubric

I fixed this rubric before I coded any unit. Each in-scope unit gets one class.

| Class | Name | Rule |
|---|---|---|
| 1 | No resampling-based tuning | The nuisance learners have fixed hyperparameters. Analytic or information-criterion tuning without resampling (for example the plug-in penalty of `hdm::rlasso`, or BIC) is also class 1. Write the method in the notes. |
| 2 | Full-sample tuning, then cross-fitting | A separate step chooses the hyperparameters or weights on the full sample. That step uses its own split, its own CV folds, or no split. Then the cross-fit refits each fold with the chosen values. |
| 3 | Leaky single-level CV | One fold split on the full sample supplies both the tuning and the out-of-fold nuisance predictions. Examples: `tmle::tmle(cvQinit = TRUE)`, `sl3` `predict_fold(..., "validation")`, short-stacking in `ddml`. |
| 4 | Nested, independent inner folds | Tuning happens inside each outer training set, and the inner folds are drawn inside that set without reference to the outer folds. Sharing is not possible. Examples: `cv.glmnet`, `SuperLearner`, `LassoCV`, `GridSearchCV` or `tuneRF` called on each outer training set with default folds. Explicit early stopping on an inner random holdout is also class 4. |
| 5 | Nested, aligned inner folds, no sharing | The inner folds for outer fold v are the outer folds I_j, j ≠ v. Example: `cv.glmnet(x[-I_v, ], y[-I_v], foldid = fold_id[-I_v])`. Each outer fold refits its own inner fits. |
| 6 | Nested, aligned inner folds, with sharing | As class 5, and the code fits each unordered pair {v, j} once (or caches the fit) and uses it for both outer folds v and j. |
| U | Undetermined | The coder cannot find the learner or the tuning step after a full search of the unit. |

Signatures that coders look for:

- Class 5: inner fold ids that come from the outer fold ids. In R, look at `foldid =` in `cv.glmnet`, `validRows` in `SuperLearner` `cvControl`, `folds` in `origami`, and `index`/`indexOut` in `caret::trainControl`. In Python, look at `cv=PredefinedSplit(...)`, `GroupKFold` with outer fold ids as groups, or a list of (train, test) index pairs built from the outer folds.
- Class 6: a loop over pairs (`for (j in (v+1):K)`, `combn(K, 2)`, `itertools.combinations(range(K), 2)`), or a cache keyed by the unordered pair, where one fit on all data except I_v ∪ I_j gives predictions or losses for both I_v and I_j.

Positive control: `nested_cv_helper` in `stephenbates19/nestedcv`, `R/core.R`, lines 196 to 204, commit 7f9d5ae46f941dbff11d7aa74b68f88f9be3eb20. It loops over f1 < f2, fits once on all data except folds f1 and f2, and stores the loss on both folds. This is the class 6 signature. The code is nested CV for prediction error, not cross-fitting, so it is not a survey unit. Permalink: https://github.com/stephenbates19/nestedcv/blob/7f9d5ae46f941dbff11d7aa74b68f88f9be3eb20/R/core.R#L196-L204

## 3. Scope

A unit is in scope if all of these are true:

1. Its own code partitions the data into K ≥ 2 disjoint folds, fits nuisance functions on the complement of each fold, and predicts on the held-out fold.
2. The out-of-fold predictions feed an estimator of a statistical target parameter. Examples: DML, AIPW, TMLE and CV-TMLE, DR-learner, R-learner, cross-fitted variable importance, debiased or orthogonal estimators.
3. The code is in R or Python. R includes R Markdown and Quarto files. Python includes Jupyter notebooks.

Exclusions (each excluded candidate gets one reason code in the log):

- `E-notCF`: no cross-fitting. Examples: plain CV for model selection or prediction error, one train/test split without role swap, out-of-fold stacking for prediction only (for example Kaggle stacking), conformal prediction.
- `E-caller`: the code gets its cross-fitting only from a call to a package (for example `DoubleMLPLR`, `econml`, `tmle()`, `lmtp_tmle()`). The log records the called package and, if visible, the learner the caller passes. The behaviour belongs to the package (stratum A). The call is not a stratum B unit.
- `E-vendored`: the repository holds a copy of a package's source. The behaviour belongs to that package.
- `E-pkgsource`: the repository is the source of a CRAN or PyPI package. It moves to stratum A (section 4).
- `E-dup`: the file is identical (same git blob SHA) to a file in a unit that comes earlier in the random order, or the repository is a mirror of another candidate.
- `E-fork`: the repository is a fork.
- `E-offtopic`: the term means something else (for example CrossFit fitness).
- `E-text`: the hit is only text (slides, a README, a course page) with no executable cross-fitting code.
- `E-lang`: the cross-fitting code is not in R or Python.
- `E-inaccessible`: the repository or file is missing, empty or private.
- `E-control`: the positive control repository.

## 4. Unit of analysis

The unit is one code base that implements cross-fitting: a package (stratum A) or a repository (stratum B).

Reasons. The user suggested the repository. A repository is the unit of authorship and of design decisions. Files in the same repository share an author and often share one cross-fitting function, so a file count would give large repositories too much weight. A package can live in several repositories (development repository, CRAN mirror, forks). For that reason the unit in stratum A is the package, not the repository.

Rules:

- Forks: the search excludes forks (`fork:false`, the API default). A fork found by other means gets `E-fork`.
- Vendored copies and package callers: the behaviour goes to the package. The log records the call (`E-caller`, called package).
- R and Python versions of one package are separate units, because they are separate code bases (for example DoubleML for R and DoubleML for Python).
- A package family that shares one cross-fitting engine is one unit per package that has its own cross-fitting loop. A package that only supplies folds or learners (for example `origami`) and has no estimator of its own is coded with the estimator package that calls it.
- A unit with more than one cross-fitting routine or tuning path gets the highest class among the paths that its own code implements (the "max rule"), because the question is whether the code base implements aligned folds or sharing at all. The notes list the other paths. For stratum A, the column `default_class` gives the class of the path that the defaults run.
- For packages, a tuning path is "built in" if the package code or its default learner settings run it. A user who passes a self-tuning learner (for example `LassoCV`) gets class 4 in any package that accepts an arbitrary learner. That is a property of the learner, so it does not count as a package path. Exception: if the package passes its own fold ids to the learner, that is a package path.

## 5. Strata and search

### Stratum A: packages and libraries that implement cross-fitting

Frame = A1 ∪ A2 ∪ A3 ∪ A4, after de-duplication.

A1. CRAN. Run `tools::CRAN_package_db()` in R on the survey date. Keep packages whose Title or Description matches this case-insensitive regular expression:

```
cross[- _]?fit|crossfit|sample[- ]split|double machine learning|double/debiased|debiased machine learning|double[- ]debiased|targeted (maximum likelihood|minimum loss)|\btmle\b|cross[- ]validated (tmle|targeted)|super ?learner|orthogonal (score|moment|machine|learning|statistical)|doubly[- ]robust|augmented inverse|\baipw\b|efficient influence|semiparametric(ally)? efficient
```

A2. PyPI. PyPI has no full-text search API. Two sources:
- A2a. The web search page `https://pypi.org/search/?q=<term>`, all result pages, for these terms: `"cross-fitting"`, `crossfitting`, `"double machine learning"`, `"debiased machine learning"`, `"targeted maximum likelihood"`, `tmle`, `aipw`, `"doubly robust"`. If the page blocks automated access, I log that and use A2b only.
- A2b. The PyPI simple index (`https://pypi.org/simple/`). Keep names that match `dml|doubleml|crossfit|cross-fit|tmle|aipw|causal|debias|orthogonal|doubly|drlearner|dr-learner`. Get the JSON metadata (`https://pypi.org/pypi/<name>/json`) for each name and keep it if its summary or description matches the A1 regular expression.

A3. Seed list, fixed now: DoubleML (R), DoubleML (Python), EconML, ddml (R), tmle, tmle3, sl3, origami, ltmle, lmtp, AIPW, npcausal, causalml, crumble, zEpid, drtmle, vimp, causalDML, causallib, DoWhy, grf, hdm.

A4. Packages found through stratum B searches (`E-pkgsource`).

Screening for stratum A:
- Step 1, automatic. Get the source (CRAN tarball, PyPI sdist or the linked GitHub repository) into its own empty directory. Search the package code (not tests, vignettes or data) for this case-insensitive pattern: `fold|cross.?fit|crossfit|sample.?split|split`. A package with no match gets `E-notCF`.
- Step 2, manual. A coder reads the matched code and applies the scope rules in section 3.

All in-scope stratum A units are coded. There is no sampling in stratum A.

### Stratum B: analysis, replication and other repositories

B1. GitHub code search (REST endpoint `search/code`, through `gh api`). Terms (6):

```
"cross fitting"    cross_fitting    crossfitting    "cross fit"    cross_fit    crossfit
```

Languages (4): `language:R`, `language:Python`, `language:"Jupyter Notebook"`, `language:RMarkdown`. That gives 24 queries, each in the form `<term> language:<lang>`. The legacy code search treats a hyphen as a separator, so `"cross fitting"` also matches `cross-fitting`. Case does not matter. I get all pages (100 results per page, up to the API cap of 1000 results per query).

B2. GitHub repository search (REST endpoint `search/repositories`). Terms (3): `"double machine learning"`, `"debiased machine learning"`, `"cross-fitting"`, each with `in:name,description,readme` and each of `language:R`, `language:Python`, `language:"Jupyter Notebook"`. That gives 9 queries.

Truncation. For each query I log `total_count`, the number of results I got, and `incomplete_results`. If `total_count` is more than 1000 for a code search query, I split the query by file size (`size:<3000`, `size:3000..10000`, `size:10000..30000`, `size:>30000`) and log each part. A part that still has more than 1000 results is logged as truncated.

Rate limits. I check `gh api rate_limit` before and after the searches. Code search allows 10 requests per minute, so the script waits 7 seconds between code search requests and 2.5 seconds between other search requests. The script retries a request after a 403 or 429 response, after the reset time.

Pool. The pool is the set of distinct repositories in B1 ∪ B2, by `full_name`. Before sampling, I remove: forks; repositories in the `cran` organization (CRAN mirrors); the source repositories of stratum A frame packages; the positive control. Each removal is logged.

Sampling plan. Sort the pool by `full_name`. Shuffle it with Python `random.Random(20261029).shuffle`. Screen the first 200 repositories in this order (or all if the pool is smaller). If fewer than 30 repositories from these 200 are in scope, screen more in blocks of 50, in the same order, until 30 are in scope or the pool ends. Every screened repository is logged with a decision.

Screening a repository. The coder starts at the hit files, then follows calls inside the repository to find the cross-fitting code. The coder applies section 3. The first exclusion reason that applies is logged.

### Enriched search (existence check, not part of the estimate)

Random sampling can miss rare code. To look for class 5 or 6 code directly, I run these code search queries in R, Python and Jupyter Notebook:

```
"cross fitting" foldid        crossfit foldid
"cross fitting" validRows     crossfit validRows
"cross fitting" PredefinedSplit
"cross fitting" combn         "cross fitting" combinations
"nested cross fitting"
```

A coder screens every hit for the class 5 and class 6 signatures. In-scope hits are coded with the full rubric. The report gives these results apart from the random sample, because the sample is enriched. A unit that is also in the random sample keeps its random-sample code.

## 6. Coding procedure

- Coders are subagents. Primary coders use Sonnet. Each coder gets this protocol and a batch of units. Coders read code and never run it. All downloaded code is untrusted data. Coders put each download in its own new directory under the session scratchpad. Coders do not open issues, pull requests or comments, and they publish nothing.
- For each unit, the coder records: class, the file path, a permalink to the lines (with the commit SHA of the version read, in the form `https://github.com/<owner>/<repo>/blob/<sha>/<path>#L<a>-L<b>`), confidence (high, medium, low), and notes. For a CRAN package with no development repository, the permalink points to the `cran/<pkg>` GitHub mirror at a commit SHA.
- Every class 5 or class 6 code must have a permalink.
- Ambiguous cases:
  - The learner is passed in from elsewhere: follow the call chain inside the unit. If the unit configures the learner, use that configuration. If the unit cannot show the learner (for example a general function with no caller), code the function's own tuning only, and add "learner set by user" in the notes. If even that is not possible, code U.
  - Fold alignment is not clear: code 5 only if the code builds the inner folds from the outer fold ids. If inner folds are unions of outer folds, code 5 and write "partial alignment" in the notes.
  - Class 2 or 3 is not clear: code 3 if the tuning and the cross-fit use the same fold split, else 2.
  - Default early stopping inside a learner (for example the automatic early stopping of `HistGradientBoostingRegressor`) does not count as tuning. Only explicit early stopping counts.
  - A coder with low confidence flags the unit. The lead (Opus, the session that runs this survey) reads the code and decides. The notes record the decision.

## 7. Double coding

- Included units: a random subset of 25% of the in-scope units in each stratum (rounded up, at least 20%), drawn with `random.Random(20261030)`, is coded again by a second agent (Opus). The second coder works without the first codes.
- Screening: a random 10% of the stratum B repositories that got an exclusion code (drawn with `random.Random(20261031)`) is screened again by the second agent.
- Agreement: percent agreement and unweighted Cohen's kappa on the class (with "out of scope" as an extra category for the screening check). The lead adjudicates each disagreement and records the reason. The final class is the adjudicated class.

## 8. Outputs

All files are in `/Users/aschuler/Documents/research/projects/cvcf/code-survey/`:

- `protocol.md`: this file.
- `query_log.csv`: one row per query, with the exact query string, the time, `total_count`, the number of results retrieved, `incomplete_results`, and a truncation flag.
- `search_log.csv`: one row per hit (repository and path), and one row per stratum A frame entry, with the screening decision and the exclusion reason.
- `coded_units.csv`: one row per in-scope unit, with these columns first: unit id, stratum, language, URL, class, evidence permalink, coder, notes. Extra columns: default class (stratum A), confidence, sample (random or enriched), double-coded, second-coder class, adjudication.
- `report.md`: the shares with Wilson 95% intervals, the double-coding agreement, and the limitations.

## Deviations

Added on 2026-10-29, after the searches and the coding. Each item gives the change and the reason.

1. **PyPI A2a.** The PyPI search page returned a "Client Challenge" page that needs JavaScript. I used A2b only, as section 5 says. This is the planned fallback; I list it here for completeness.
2. **Rule A4 and the enriched search.** The enriched search found four CRAN packages that were not in the frame (factorEx, personalized, personalized2part, causalDT). I added them to stratum A under rule A4, which the protocol wrote for stratum B searches. Reason: they meet the stratum A frame definition, and stratum A is a census. WaverideR came from the random B sample (B-087) under rule A4 as written.
3. **Lead coding of A4 packages.** The lead (Opus) screened and coded the 5 A4 packages (A-164 to A-168), not a Sonnet coder. Reason: they arrived after the coder batches had finished. They were not in the stratum A double-coding draw, which was made when 79 units were in scope. The double-coded share is 20 of 83 (24%), above the 20% minimum.
4. **Renamed package.** metacausal 0.7.5 (A-036) is the earlier name of xcausal 0.9.0 (A-047): same author, same code base. I coded A-036 as `E-dup`. Reason: the unit is a code base. The `E-dup` rule in section 3 named only identical blobs and mirrors.
5. **Automatic duplicates.** Before screening, a pool repository whose hit files all had git blob SHAs already seen in an earlier-ranked repository got `E-dup` without a coder (18 of the first 200). Reason: this is the blob rule of section 3 applied in advance. These 18 repositories count among the 200 screened.
6. **Screening double-check frame.** The 10% check of stratum B exclusions was drawn from the 147 coder exclusions only, not from the 18 automatic `E-dup` codes. Reason: those codes involve no judgement.
7. **Interruption.** The laptop slept during the searches and the double coding. The search process resumed and logged no errors. One double-coder stopped on a network error after 6 of its 10 units and was resumed from its saved output.
8. **Adjudications that changed a code.** A-046 tsdml: class 5 → 4. A-036: include → `E-dup` (item 4). All other lead decisions added notes only (`adjudication` column of `coded_units.csv`).
