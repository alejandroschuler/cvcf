# Slice b: Computational cross-validation

## Query log
| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| 1 | 2026-10-29 | Semantic Scholar snippet API | nested CV leave-two-folds-out shared fits; nested CV K(K-1)/2 number of model fits; nested CV reuse models inner outer loop; leave-pair-out CV RLS nested efficient | HTTP 429 on every attempt (about 12 tries with backoff). No results. |
| 2 | 2026-10-29 | Semantic Scholar snippet API | (script retry with 10 s backoff, 2 queries) | still 429 |
| 3 | 2026-10-29 | Paperpile bib grep | pahikkala, airola, joulani, izbicki, krueger, giordano, rad/maleki, beirami, cawley, erickson, ledell, feurer, bischl, nested | Only Krueger & Tian and Izbicki & Lee (unrelated). No target is in the library. |
| 4 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "leave-two-folds-out" | 0 |
| 5 | 2026-10-29 | OpenAlex fulltext | "leave-two-folds-out" | 7 (all image-quality papers, plus Cross-Validation Conformal Risk Control 2024) |
| 6 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "K(K-1)/2" | 35; hit: Cao & Stringer 2026; also Coyle thesis 2017 |
| 7 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "inner folds" "outer folds" reuse "same models" | 17, all applied papers |
| 8 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "pairs of folds" | 41; hit: Cao & Stringer 2026; rest applied |
| 9 | 2026-10-29 | OpenAlex fulltext | "leave-two-out" "nested cross-validation" "number of fits"; "same training set" inner outer "fitted once" | 0, 0 |
| 10 | 2026-10-29 | WebSearch | Pahikkala leave-pair-out RLS efficient nested CV | Pahikkala sparse-RLS 2012, Airola 2011 abstract. No nested CV. |
| 11 | 2026-10-29 | WebSearch | "Computational Considerations for Targeted Learning" 2017 | Coyle thesis (SplitSequential avoids nested CV); Levy 2018 CV-TMLE |
| 12 | 2026-10-29 | WebSearch | Airola 2011 leave-pair-out AUC pdf | Only paywalled / 403 repository copies; PDF needed |
| 13 | 2026-10-29 | WebSearch (extended) | nested CV inner folds are remaining outer folds, shared, halves computation | Nothing relevant (generic leakage pages) |
| 14 | 2026-10-29 | WebSearch | efficient nested CV computational shortcut reuse fitted models | Cao & Stringer 2026; Waterloo master's thesis (Cao); fast CV for kernel PLS (arXiv 2401.13185); SVM seeding (AAAI) |
| 15 | 2026-10-29 | WebSearch | Izbicki algebraic classifiers; Pahikkala exact efficient LPO | metadata only |
| 16 | 2026-10-29 | arXiv/JMLR/PMLR PDF download + pdftotext + grep | Cao&Stringer 2609.04126; Levy 1811.04573; Rad&Maleki 1801.10243; Beirami 1701.04112; Giordano 1806.00550; Wilson 2003.00617; Bischl 2107.05847; Bach 2402.04674; Krueger JMLR 2015; Joulani arXiv 1507.00066; Izbicki ICML 2013 + supp; RLScore JMLR 16-470 | grep for nested, reuse, share, cache, leave-two, K(K-1)/2, same folds, aligned, jackknife |

Note: the Semantic Scholar snippet endpoint was unusable (rate limited), so the phrase searches ran through OpenAlex fulltext and WebSearch instead. OpenAlex fulltext coverage is partial.

## Sources

### Cao & Stringer 2026
- Citation: Cao, S. and Stringer, A., 2026, Fast Computation of Nested Cross-Validation for Penalized Regression, arXiv:2609.04126v2 (stat.CO)
- Link: https://arxiv.org/abs/2609.04126
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/CaoStringer2026.pdf (text: CaoStringer2026.txt)
- Ideas touched: 1
- Proposed verdict: documents it (idea 1, for the Bates et al. nested CV used for error estimation, not for tuning)
- Evidence: Section 1 (p. 5, after Eq. 9): "total complexity after removing some redundant computations is LK(K+1)/2 model fits"; Appendix B (p. 15): "we need to compute K(K - 1)/2 double folds residuals" and K one-fold residuals. K(K-1)/2 pair fits plus K full-training fits gives K(K+1)/2.
- Grep string: some redundant computations is LK(K + 1)/2 model fits
- How the inner folds are formed: aligned with outer folds (Bates et al. nested CV: for each j, K-1 fold CV on T(-I_j))
- Notes: Counts unordered pairs of folds and calls the other fits redundant, so the sharing is documented in the count. The text does not say in so many words that fits (v,j) and (j,v) coincide. The paper's own method replaces refits with closed-form ridge algebra (hat-matrix pair-fold formula, Proposition 1). It does not treat tuning over L candidates by nested CV, and no jackknife. Also Appendix B Tables 2 and 3 are FLOP counts per pair of folds I_jk. The cited cost says "K-1 additional model fits per fold" before the redundancy removal. Published 2026, so it is newer than the Bates et al. code (it cites Bates 2024).

### Joulani, Gyorgy & Szepesvari 2015 (TreeCV)
- Citation: Joulani, P., Gyorgy, A., Szepesvari, C., 2015, Fast Cross-Validation for Incremental Learning, IJCAI (arXiv:1507.00066)
- Link: https://arxiv.org/abs/1507.00066
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/Joulani2015_TreeCV.pdf
- Ideas touched: related to 1 (shared training sets of two held-out chunks, via incremental updating)
- Proposed verdict: mentions a related idea
- Evidence: Section 3 (p. 3): "the training sets Z \ Zi and Z \ Zj are almost identical", exploited by learning shared examples once, then incrementing.
- Grep string: training sets Z \ Zi and Z \ Zj are almost
- How the inner folds are formed: n/a (plain k-CV, no nesting, no tuning loop reuse)
- Notes: Reuses a partially trained model for two training sets that differ by two chunks. It needs an incremental learner. It does not treat nested CV, aligned folds, or cached leave-two-out fits. It contrasts with Izbicki 2013 as the other general fast-CV method.

### Izbicki 2013
- Citation: Izbicki, M., 2013, Algebraic classifiers: a generic approach to fast cross-validation, online training, and parallel training, ICML (PMLR 28)
- Link: http://proceedings.mlr.press/v28/izbicki13.pdf
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/Izbicki2013.pdf
- Ideas touched: none (grep for nested, leave-two, tuning found nothing)
- Proposed verdict: not relevant (fast k-fold CV by merging models; mergeable models only, no nested CV)
- Evidence: whole text, no hit for nested / double / leave-two / hyper
- Grep string: n/a
- How the inner folds are formed: n/a
- Notes: Joulani et al. describe it as O(n+k) k-CV by merging models trained on disjoint chunks.

### Bach et al. 2024
- Citation: Bach, P. et al., 2024, Hyperparameter tuning for causal inference with double machine learning (arXiv:2402.04674)
- Link: https://arxiv.org/abs/2402.04674
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/Bach2024_DML_tuning.pdf
- Ideas touched: none (cost statement only)
- Proposed verdict: aligned without sharing. The text says tuning "directly on the same partition" as the cross-fitting folds.
- Evidence: Section 3 (page 6), "This approach takes K-times the calculation power of the other two."
- Grep string: perform cross-validation based hyperparameter optimization
- How the inner folds are formed: aligned with outer folds. The wording is "directly on the same partition (or fold) which is used for predicting the nuisance components". The coordinator should read it to confirm the inner folds equal the other cross-fitting folds. Wording is ambiguous.
- Notes: Confirms the secondary summary: the on-folds scheme costs a factor K. No mention of pair sharing, leave-two-out, or K(K-1)/2.

### Bischl et al. 2023 (HPO review)
- Citation: Bischl et al., 2023, Hyperparameter optimization: foundations, algorithms, best practices and open challenges, WIREs DMKD (arXiv:2107.05847)
- Link: https://arxiv.org/abs/2107.05847
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/Bischl2023_HPO.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Section 4.4 and Figure 10 describe nested resampling with a fresh inner CV on each outer training set. No sharing, caching or aligned folds text found.
- Grep string: each HPC is evaluated on an inner CV
- How the inner folds are formed: fresh inner folds
- Notes: Key paper for HPO nested resampling. The absence of the idea is a finding.

### Levy 2018 (An easy implementation of CV-TMLE)
- Citation: Levy, J., 2018, An Easy Implementation of CV-TMLE, arXiv:1811.04573
- Link: https://arxiv.org/abs/1811.04573
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/Levy2018_easy_CVTMLE.pdf
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Section 3 fits an ensemble learner on each training set; no nested-CV cost or reuse text.
- Grep string: we use an ensemble learning package such as
- How the inner folds are formed: not stated
- Notes: No mention of nested CV, reuse or leave-two-out.

### Not relevant checks (grep for nested, reuse, share, cache, leave-two, aligned found no relevant text)
- Rad & Maleki 2020 (arXiv:1801.10243), Beirami et al. 2017 (arXiv:1701.04112): approximate LOO only.
- Giordano et al. 2019 (arXiv:1806.00550): infinitesimal jackknife. Says results apply to "leave-k-out" weights (p. 1), no nested CV.
- Wilson et al. 2020 (arXiv:2003.00617): approximate CV; footnote 1 says it covers "k-fold and leave-pair-out CV" by treating each fold as a datapoint. No nested CV or sharing.
- Krueger et al. 2015 (JMLR, sequential testing): not relevant.
- Pahikkala et al. RLScore (JMLR 17, 16-470): LPO leaves out pairs of instances, not folds. No nested CV found. Local copy RLScore_JMLR.pdf in the download folder.
- Local copies: files of the same names in /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/b/ (RadMaleki2020, Beirami2017, Giordano2019, Wilson2020, Krueger2015).

## PDFs needed
- Airola, Pahikkala, Waegeman, De Baets, Salakoski 2011, CSDA 55(4), DOI 10.1016/j.csda.2010.11.018. Needed to see whether LPO counts pairs and whether nested LPO is treated. Repository copy (utupub.fi) returned HTTP 403; core.ac.uk returned HTML.
- Pahikkala et al. 2008, Exact and efficient leave-pair-out cross-validation for ranking RLS (AKRR 2008). No PDF found.
- Pahikkala et al. 2012, Efficient cross-validation for kernelized least-squares regression with sparse basis expansions, Machine Learning 87 (DOI 10.1007/s10994-012-5287-6). Fast hold-out of H points; may mention nested CV.
- Cawley & Talbot 2004 (efficient LOO for kernel methods), Feurer et al. auto-sklearn, LeDell & Poirier 2020 (H2O AutoML), Bischl et al. 2012 (Evolutionary Computation): not opened.
- Bates, Hastie & Tibshirani appendix C is covered by another slice.

## Leads for other slices
- Cao & Stringer 2026 is a follow-up to Bates et al. and cites them. Its master's thesis ("On Fast Computation of Nested Cross-Validation", UWaterloo, https://uwspace.uwaterloo.ca/items/96662776-8c92-445d-90db-d8b5dcbfc44e) may give more explicit sharing text.
- Coyle PhD thesis, "Computational Considerations for Targeted Learning" (UC Berkeley, 2017, https://escholarship.org/uc/item/9kh0b9vm): SplitSequential CV avoids nested CV in CV-SL; relevant to the targeted-learning slice.
- "Cross-Validation Conformal Risk Control" (2024, ISIT, doi 10.1109/isit57864.2024.10619172) matched the phrase "leave-two-folds-out" in OpenAlex fulltext.
- Fast CV by sufficient statistics for kernel PLS (arXiv:2401.13185) and AAAI SVM seeding paper (reuse of the h-th SVM): related reuse, not checked.
