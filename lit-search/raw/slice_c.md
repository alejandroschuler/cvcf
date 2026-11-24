# Slice c: Semiparametric and causal inference

## Query log
| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| 1 | 2026-10-29 | arXiv download + pdftotext | Bach et al. 2024 (2402.04674), grep factor/nested/on-folds/cost | read Sec. 3 sample splitting; hit |
| 2 | 2026-10-29 | arXiv download | Ahrens et al. (2401.01645), grep nested/short-stack/computational | read Sec. 3; hit |
| 3 | 2026-10-29 | arXiv download | McClean et al. 2024 (2403.15175), grep nested/same fold/tuning/cost | no nested CV, no sharing |
| 4 | 2026-10-29 | Paperpile PDFs | Chernozhukov 2018, Zheng & van der Laan 2010, Phillips 2023, Newey & Robins 2018, Zivich & Breskin 2021, Dudoit & van der Laan 2005: grep nested/tuning/cross-valid/computational/reuse | only Zivich & Breskin touch cost; Dudoit not grepped in depth |
| 5 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-fitting+super+learner+computational+cost | HTTP 429 (all retries) |
| 6 | 2026-10-29 | Semantic Scholar snippet API | cross-validated+TMLE+super+learner+nested+cross-validation+folds | HTTP 429 |
| 7 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-fitting+tuning+folds+double+machine+learning | HTTP 429 |
| 8 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-validation+same+folds+reuse+fits+leave-two-folds-out | HTTP 429 (several retries over ~5 min). Snippet API unusable this session |
| 9 | 2026-10-29 | WebSearch | "nested cross-fitting" OR "nested cross-validation" super learner within cross-fitting TMLE computational cost | Rudnicki BBC-CV, Ellul 2024, no hit on idea |
| 10 | 2026-10-29 | WebSearch | CV-TMLE super learner inner CV folds same as CV-TMLE folds, vdL & Rose ch. 27 | SuperLearner innerCvControl doc; book chapter text not found |
| 11 | 2026-10-29 | WebSearch | Coyle 2017 dissertation Computational considerations for targeted learning | eScholarship item 9kh0b9vm (author unconfirmed); PDF fetch returned empty |
| 12 | 2026-10-29 | WebSearch | Balzer Westling Demystifying statistical inference ... | AJE 2021 (kwab200), not 2023; no nested detail found |
| 14 | 2026-10-29 | WebSearch | tlverse sl3 CV-TMLE cross-validated super learner nested origami same folds | sl3 docs: cv_control for nested CV; no sharing statement |
| 15 | 2026-10-29 | OpenAlex title_and_abstract | "nested cross-fitting" | 6 results; none on tuning |
| 16 | 2026-10-29 | OpenAlex title_and_abstract | "short-stacking" | 1019 junk (fuel cells); no use |
| 17 | 2026-10-29 | OpenAlex title_and_abstract | "double cross-fitting" "super learner" | 1: Pharm Stat 2025 doi 10.1002/pst.70022 (unread) |
| 18 | 2026-10-29 | WebSearch | "nested cross-fitting" nuisance selection tuning inside cross-fitting folds DML | arXiv 2601.01471 (different meaning of nested), DoubleML tune_on_folds |
| 19 | 2026-10-29 | WebFetch | DoubleML R refman: tune_on_folds, n_folds_tune | quoted below |
| 20 | 2026-10-29 | arXiv download | Ellul et al. 2405.15242, Rudnicki 2003.08342, 2601.01471: grep nested/inner/reuse | see sources |

Not done: Jacob 2020, van der Laan & Rose 2011 CV-TMLE chapter, Polley & van der Laan 2010, van der Laan-Polley-Hubbard 2007, Naimi et al. 2023, Balzer & Westling full text, McClean not read beyond grep. A mistaken download (arXiv 2003.03191 is Knaus, not Jacob) was deleted.

## Sources

### Bach et al. 2024
- Citation: Bach, Schacht, Chernozhukov, Klaassen, Spindler. Hyperparameter tuning for causal inference with double machine learning: a simulation study. CLeaR 2024, PMLR 236:1065-1117.
- Link: https://arxiv.org/abs/2402.04674
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/c/bach2024.pdf (text: bach2024.txt)
- Ideas touched: none (states cost only)
- Proposed verdict: aligned without sharing (inner folds possibly aligned; wording ambiguous). Cost claim VERIFIED.
- Evidence: Sec. 3 (sample splitting), "On folds" paragraph, p. 6: "This approach takes K-times the calculation power of the other two."
- Grep string: takes K-times the calculation power of the other
- How the inner folds are formed: ambiguous. Text: CV tuning "with the observations i not in I_k directly on the same partition (or fold) which is used for predicting the nuisance components." Reads as aligned (inner folds = remaining outer folds), but not stated explicitly. The other two schemes use independent splits.
- Notes: The K factor is relative to full-sample tuning, not a nested K(K-1) count. No mention of sharing or reuse. Fig. 2 panel (c) shows the scheme.

### Ahrens, Hansen, Schaffer, Wiemann (ddml)
- Citation: Model averaging and double machine learning. J. Applied Econometrics 2025.
- Link: https://arxiv.org/abs/2401.01645
- Local copy: .../pdfs/c/ahrens2024.pdf
- Ideas touched: related to 1 (cost of the inner loop; short-stacking avoids it)
- Proposed verdict: mentions a related idea
- Evidence: Sec. 3 p. 10-11: cost of DDML with stacking "proportional to K × V × J"; short-stacking cost "only proportional to K × J". Pooled stacking "collects the cross-validated predicted values" from each cross-fit step; cost "approximately the same as" conventional stacking.
- Grep string: Cross-fitting thus serves a double purpose
- How the inner folds are formed: n/a for short-stacking (no inner CV). Conventional stacking: V-fold CV inside each training set, folds not specified as aligned.
- Notes: Example K=5, J=10, V=5 gives "more than 250 candidate learners" to fit. Short-stacking avoids nesting by weighting the outer out-of-fold predictions. It changes the estimator, so it does not share fits.

### Chernozhukov et al. 2018 (DML)
- Citation: Double/debiased machine learning for treatment and structural parameters. Econometrics J. 21(1).
- Link: https://doi.org/10.1111/ectj.12097
- Local copy: Paperpile: .../All Papers/C/Chernozhukov et al. 2018 - Double - debiased machine learning for treatment and structural parameters.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Tuning appears only as "penalty parameter chosen by tenfold cross-validation" (empirical section). No statement about tuning inside folds or its cost. (Median aggregation not checked.)
- Grep string: chosen by tenfold cross-validation
- How the inner folds are formed: not stated
- Notes: Absence of any nested-CV discussion is a finding.

### Zheng & van der Laan 2010
- Citation: Asymptotic theory for cross-validated targeted maximum likelihood estimation. UC Berkeley Div. Biostat. Working Paper 273.
- Link: https://biostats.bepress.com/ucbbiostat/paper273/
- Local copy: Paperpile: .../All Papers/Z/Zheng and Laan 2010 - Asymptotic theory for cross-validated targeted maximum likelihood estimation.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Super learner appears only as initial estimator: "allow the full utilization of loss based super learning to obtain the initial estimator."
- Grep string: full utilization of loss based super learning
- How the inner folds are formed: not stated
- Notes: Greps for nested, inner, reuse found nothing. The chapter in van der Laan & Rose 2011 was not available.

### Zivich & Breskin 2021
- Citation: Machine learning for causal inference: on the use of cross-fit estimators. Epidemiology 32(3).
- Link: https://doi.org/10.1097/EDE.0000000000001332
- Local copy: Paperpile: .../All Papers/Z/Zivich and Breskin 2021 - Machine Learning for Causal Inference - On the Use of Cross-fit Estimators.pdf
- Ideas touched: none (cost statements only)
- Proposed verdict: not relevant
- Evidence: Discussion: "alternative approaches may be required for hyper-parameter tuning within the cross-fitting procedure" (cites Wong et al. 2019). Also "Computational costs may limit cross-fit procedures to estimators with closed-form variances."
- Grep string: alternative approaches may be required for hyper-parameter tuning
- How the inner folds are formed: n/a
- Notes: Acknowledges the cost of tuning and bootstrap under cross-fitting but proposes nothing.

### Phillips et al. 2023
- Citation: Practical considerations for specifying a super learner. Int. J. Epidemiol.
- Link: https://doi.org/10.1093/ije/dyad023
- Local copy: Paperpile: .../All Papers/P/Phillips et al. 2023 - Practical considerations for specifying a super learner.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: V choice discussed for computation ("increasing V increases computation time"); grep for nested, cross-fit, same fold, reuse found no hits for those terms.
- Grep string: increases computation time
- How the inner folds are formed: n/a
- Notes: Check the TMLE section if the coordinator wants fold-specification text on CV-TMLE; my grep for "cross-fit" returned nothing.

### Newey & Robins 2018 and McClean et al. 2024 (double cross-fitting)
- Citation: Newey & Robins, Cross-fitting and fast remainder rates for semiparametric estimation (arXiv 1801.09138); McClean, Balakrishnan, Kennedy, Wasserman, Double cross-fit doubly robust estimators: beyond series regression (arXiv 2403.15175).
- Link: https://arxiv.org/abs/2403.15175
- Local copy: Newey & Robins: Paperpile (N/Newey and Robins 2018 ...); McClean: .../pdfs/c/mcclean2024.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Double cross-fitting means separate samples for two nuisance estimators, not nested CV. McClean notes monotone bias-variance tradeoff in tuning parameters and cites McGrath & Mukherjee "Nuisance function tuning and sample splitting for optimal doubly robust estimation" (a possible lead). No sharing statement.
- Grep string: nuisance estimators on separate, independent samples
- How the inner folds are formed: n/a
- Notes: Newey & Robins grep gave no nested/tuning hits.

### Rudnicki et al. 2020 (BBC-CV)
- Citation: Bootstrap bias corrected cross validation applied to super learning.
- Link: https://arxiv.org/abs/2003.08342
- Local copy: .../pdfs/c/rudnicki.pdf
- Ideas touched: related to 1 (avoid nested CV by reusing predictions already computed)
- Proposed verdict: mentions a related idea
- Evidence: Sec. 1.3: BBC advantage is small cost: "elementary predictions are computed only once". Sec. 1.2 counts nested SL: all learners "run 110 times" for 10x10.
- Grep string: elementary predictions are computed only once
- How the inner folds are formed: fresh nested loop (Algorithm 3), not aligned
- Notes: Counts nested cost and reuses out-of-fold predictions to avoid it. It evaluates SL performance, not a cross-fit estimator.

### Ellul, Carlin, Vansteelandt, Moreno-Betancur (2024/2025)
- Citation: Causal machine learning methods and use of cross-fitting in settings with high-dimensional confounding. Stat. Med.
- Link: https://arxiv.org/abs/2405.15242
- Local copy: .../pdfs/c/tmle_sl_2405.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: SL "with 10-fold cross-validation" inside cross-fitting; no statement on aligned folds, nested count or reuse. Cites Zheng & van der Laan 2011.
- Grep string: SL was used with 10-fold cross-validation
- How the inner folds are formed: not stated
- Notes: Typical applied practice, nested without discussion.

### DoubleML software docs
- Citation: DoubleML R package reference, arguments tune_on_folds, n_folds_tune.
- Link: https://search.r-project.org/CRAN/refmans/DoubleML/html/DoubleML.html
- Local copy: none (web page, fetched via summarizer)
- Ideas touched: none
- Proposed verdict: not relevant (docs do not say how tuning folds are formed)
- Evidence: tune_on_folds: "Indicates whether the tuning should be done fold-specific or globally."
- Grep string: tuning should be done fold-specific or globally
- How the inner folds are formed: not stated (separate rsmp "cv", 5 folds by default)
- Notes: Fetched with a small-model summarizer, so wording should be re-checked by the coordinator.

### arXiv 2601.01471 (nested cross-fitting, different meaning)
- Citation: Double machine learning of continuous treatment effects with additive instrumental variables.
- Link: https://arxiv.org/abs/2601.01471
- Local copy: .../pdfs/c/nested2601.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Algorithm E.1 "Nested cross-fitting procedure" splits the outer-fold remainder into J inner folds to estimate a distribution, not to tune.
- Grep string: Nested cross-fitting procedure
- How the inner folds are formed: fresh inner split of the complement (not aligned)
- Notes: Name collision only.

## PDFs needed
- Coyle, J. (2017) Computational considerations for targeted learning, UC Berkeley dissertation, eScholarship https://escholarship.org/uc/item/9kh0b9vm (author unconfirmed, automated PDF fetch returned empty). Discusses origami/sl3 nested CV design.
- van der Laan & Rose (2011) Targeted Learning, Springer; Zheng & van der Laan chapter "Cross-validated targeted minimum-loss-based estimation" (book, DOI 10.1007/978-1-4419-9782-1_27). Key for how the SL inside CV-TMLE is cross-validated.
- Polley & van der Laan (2010) Super learner in prediction, UCB Biostat WP 266; van der Laan, Polley & Hubbard (2007), SAGMB.
- Jacob (2020) Cross-fitting and averaging for ML estimation of HTE, arXiv 2007.02852 (not downloaded).
- Balzer & Westling 2021 AJE kwab200 and Naimi, Mishler, Kennedy 2023 AJE (note: Balzer and Westling is 2021, not 2023) (not read).

## Leads for other slices
- Wong et al. 2019 Epidemiology "Can hyperparameter tuning improve the performance of a super learner?" (cited by Zivich & Breskin for tuning inside cross-fitting).
- McGrath & Mukherjee, Nuisance function tuning and sample splitting for optimal doubly robust estimation.
- Pharm Stat 2025 doi 10.1002/pst.70022, double cross-fitting TMLE splits and repetitions (unread).
- SuperLearner R package `innerCvControl` (inner folds per outer fold; documentation only, folds not tied to outer folds).
- sl3 `Lrnr_sl` `cv_control` "intended for use in a nested cross-validation scheme"; sl3 NEWS entry about `Lrnr_cv_selector` using wrong folds.
