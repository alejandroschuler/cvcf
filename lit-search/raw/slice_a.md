# Slice a: Nested / double CV and model-selection classics

## Query log
| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| 1 | 2026-10-29 | Paperpile library (ls, grep on paperpile.bib) | Stone, Geisser, Varma, Cawley, Krstajic, Wainer, Filzmoser, Baumann, Westerhuis, Smit, Bates, Dinh, Mosier | Only Arlot & Celisse 2010 present (plus unrelated Stone 1982). All others absent. |
| 2 | 2026-10-29 | arXiv / JMLR / GMD direct download | Bates 2104.00673, Cawley & Talbot JMLR 11, Wainer & Cawley arXiv:1809.09446, Dinh & Aires GMD 15, 3519 | Downloaded and searched with pdftotext. First guess for Dinh (gmd-15-4569) was the wrong paper (CLIMFILL); deleted and replaced. |
| 3 | 2026-10-29 | Europe PMC REST (DOI lookup, fullTextXML) | Varma & Simon 2006; Krstajic et al. 2014; Baumann & Baumann 2014 | Full texts retrieved (publisher site blocked by Cloudflare). |
| 4 | 2026-10-29 | Semantic Scholar snippet/search API | 7 phrase queries (nested CV "same folds"; leave two folds out; K(K-1)/2 models; inner reuses outer folds; computational savings shared fits; double CV cost; k x l-fold CV) | All returned HTTP 429 after retries. Nothing obtained from Semantic Scholar. Replaced by OpenAlex (rows 5-7). |
| 5 | 2026-10-29 | OpenAlex `filter=cites:W3146796711` | Forward citations of Bates et al. | 463 citing works, titles and abstracts screened by keyword. About 10 opened or checked. |
| 6 | 2026-10-29 | OpenAlex `fulltext.search` | `"leave-two-folds-out"` | 7 hits. Relevant: Cross-Validation Conformal Risk Control. Rest are light-field image quality papers. |
| 7 | 2026-10-29 | OpenAlex `fulltext.search` | `"K(K-1)/2" "nested cross-validation"` | 35 hits. Relevant: Cao & Stringer 2026 (Fast Computation of Nested CV); "Computational Considerations for Targeted Learning" (2017, no PDF). |
| 8 | 2026-10-29 | OpenAlex `fulltext.search` | `"leave two folds out" "nested cross-validation"` | 0 |
| 9 | 2026-10-29 | OpenAlex `fulltext.search` | `"inner folds" "outer folds" "same partition"` | 15, all applied ML papers, not screened further |
| 10 | 2026-10-29 | OpenAlex `fulltext.search` | `"nested cross-validation" "same folds"` | 258, top 12 titles are applied papers or Bates; noise |
| 11 | 2026-10-29 | OpenAlex `fulltext.search` | `"double cross-validation" "computational cost" "same folds"` | 0 |
| 12 | 2026-10-29 | OpenAlex `fulltext.search` | `"nested cross-fitting" "same folds"` | 1 (unrelated DML paper, not opened) |
| 13 | 2026-10-29 | WebSearch | Wainer & Cawley 2021 arXiv id | arXiv:1809.09446 |
| 14 | 2026-10-29 | WebSearch | Stone 1974 "double cross" pdf | Found only an instructor-hosted copy at a university course site (not downloaded, see PDFs needed). |
| 15 | 2026-10-29 | WebSearch | Filzmoser Liebmann Varmuza repeated double cross validation | Abstract and R-package docs only. |
| 16 | 2026-10-29 | WebFetch | rdrr.io chemometrics `mvr_dcv` docs | Inner and outer segments set by separate arguments; no sharing mentioned. |
| 17 | 2026-10-29 | WebSearch | nested CV "inner folds" same as "outer folds" reuse fits K(K-1)/2 | Nothing relevant. |
| 18 | 2026-10-29 | WebSearch | "k x l-fold cross-validation" nested | Nothing relevant (generic tutorials). |

## Sources

### Cao & Stringer 2026 (arXiv 2609.04126)
- Citation: Shuyang (Henry) Cao and Alex Stringer, "Fast Computation of Nested Cross-Validation for Penalized Regression", arXiv:2609.04126v2 [stat.CO], Sept 2026.
- Link: https://arxiv.org/abs/2609.04126
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/fastncv2026.pdf (text: fastncv2026.txt)
- Ideas touched: 1
- Proposed verdict: documents it (count only; the argument for why is not spelled out)
- Evidence: Section 2.4 (page 5 of the PDF), the sentence on cost of Bates et al. nested CV, and Appendix B. "total complexity after removing some redundant computations is LK(K + 1)/2 model fits". Appendix B: "we need to compute K(K − 1)/2 double folds residuals".
- Grep string: removing some redundant computations is LK(K + 1)/2 model fits
- How the inner folds are formed: aligned with outer folds (Bates et al. scheme: (K−1)-fold CV on T(−I_j) using the remaining folds)
- Notes: States the shared count K(K−1)/2 pair fits plus K outer fits (= K(K+1)/2) per repetition, for the Bates et al. scheme. It does not say "pair (j,k) equals pair (k,j)" in words, and it exploits the pairing for a closed-form ridge shortcut. The coordinator should read Section 2.4 and Appendix B to decide whether this is explicit enough. The paper is dated Sep 2026, so check for the version history.

### Bates, Hastie & Tibshirani 2024
- Citation: Bates, Hastie, Tibshirani, "Cross-validation: what does it estimate and how well does it do it?", JASA 2024; arXiv:2104.00673.
- Link: https://arxiv.org/abs/2104.00673
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/bates2024.pdf (text: bates2024.txt)
- Ideas touched: 1 (aligned folds only)
- Proposed verdict: aligned without sharing
- Evidence: Footnote 2 (Section 4, below Figure 10): "this is what is computed internally during NCV". Algorithm 1: `inner_crossval(X, Y, {I_1..I_K} \ I_k)`, so the inner folds are the remaining outer folds, and each (k, j) pair is fit separately inside the loop, with no mention of caching. Discussion: nested CV "uses about 1000 times more model fits" than standard CV (R=200 repeats). Appendix F.8 recommends about 200 random splits. No count of fits per repetition; no K(K−1)/2.
- Grep string: holds out 2 folds at a time
- How the inner folds are formed: aligned with outer folds
- Notes: Confirms the brief. No appendix text on sharing. Remark 4 and Section 4.3.3 note that the fits use n(K−2)/K and n(K−1)/K points.

### Dinh & Aires 2022
- Citation: Dinh and Aires, "Nested leave-two-out cross-validation for the optimal crop yield model selection", Geosci. Model Dev. 15, 3519–3535, 2022.
- Link: https://doi.org/10.5194/gmd-15-3519-2022
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/dinh2022.pdf (text: dinh2022.txt). This is the correct paper; the earlier wrong file was deleted.
- Ideas touched: 1 (leave-two-out structure, ordered count)
- Proposed verdict: aligned without sharing
- Evidence: Section 3.2.1: "the number of folds nfold = nsamp × (nsamp − 1)". Same section: "also called k × l-fold cross-validation when l = k − 1". Section 3.2.2: for each test point there are (nsamp−1) validation sets and training sets. No mention of symmetry, reuse, or halving. Appendix A has pseudo-code (not read line by line).
- Grep string: nfold = nsamp × (nsamp − 1)
- How the inner folds are formed: aligned with outer folds (leave-one-out as both outer and inner; validation point drawn from the remaining n−1)
- Notes: Counts n(n−1) ordered fits, never n(n−1)/2. Useful because it names the scheme "k × l-fold CV with l = k−1" explicitly. Its forward citations were not screened (Semantic Scholar was rate limited and OpenAlex citation lookup was not run for this paper).

### Cross-Validation Conformal Risk Control (Cohen, Simeone et al. 2024)
- Citation: "Cross-Validation Conformal Risk Control", ISIT 2024; arXiv:2401.11974 (author list not verified).
- Link: https://arxiv.org/abs/2401.11974
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/cvcrc2024.pdf (text: cvcrc2024.txt)
- Ideas touched: 1 (related)
- Proposed verdict: mentions a related idea
- Evidence: Proof section, Eq. (37): "augmented leave-two-folds-out (L2O) set as the augmented set without the two indexed folds". The L2O sets appear in an exchangeability argument for a conformal method, not in a computational count.
- Grep string: augmented leave-two-folds-out (L2O) set
- How the inner folds are formed: n/a
- Notes: Uses the leave-two-folds-out object that the K-fold fits make available, so it parallels the symmetry. It is not about nested CV tuning.

### Asymptotics of K-fold CV (Li 2023, JAIR) and Out-of-sample R² (Hawinkel et al. 2023)
- Citation: "Asymptotics of K-Fold Cross Validation", JAIR 2023; "Out-of-Sample R²: Estimation and Inference", Amer. Statistician 2023 (arXiv:2302.05131). Author names not verified.
- Link: https://doi.org/10.1613/jair.1.13974 ; https://arxiv.org/abs/2302.05131
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/asymp_kfold2023.pdf ; oosr2_2023.pdf
- Ideas touched: none (cite Bates nested CV only)
- Proposed verdict: not relevant
- Evidence: JAIR: nested CV "more computationally intensive than our analytic standard errors". R²: notes the nested CV scheme trains on n(k−2)/k points. Neither counts fits or mentions sharing.
- Grep string: more computationally intensive than our analytic standard errors
- How the inner folds are formed: aligned with outer folds (they follow Bates et al.), not stated
- Notes: Typical forward citations of Bates et al. Screening of the other roughly 450 citing titles found nothing about fit counts.

### Varma & Simon 2006
- Citation: Varma and Simon, "Bias in error estimation when using cross-validation for model selection", BMC Bioinformatics 7:91, 2006.
- Link: https://doi.org/10.1186/1471-2105-7-91
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/varma2006.xml (Europe PMC full text XML) and varma2006.txt
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Methods describe two CV loops: "the inner loop is part of the wrapper algorithm and the outer loop computes an estimate" of error. No mention of fold reuse; "For computational efficiency" refers to a simplified wrapper algorithm.
- Grep string: the inner loop is part of the wrapper algorithm
- How the inner folds are formed: fresh random inner folds (new split inside each outer training set), not stated explicitly
- Notes: Standard nested CV. Krstajic et al. note it equals Stone's cross-validatory assessment of cross-validatory choice.

### Krstajic et al. 2014
- Citation: Krstajic, Buturovic, Leahy, Thomas, "Cross-validation pitfalls when selecting and assessing regression and classification models", J. Cheminformatics 6:10, 2014.
- Link: https://doi.org/10.1186/1758-2946-6-10
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/krstajic2014.xml and krstajic2014.txt
- Ideas touched: none (cost discussed only in general)
- Proposed verdict: not relevant
- Evidence: Discussion: "The computational cost is usually mentioned as the main drawback of nested cross-validation." Also states that Varma and Simon's nested CV "is the same as" Stone's cross-validatory assessment of cross-validatory choice. Repeats nested CV 50 times to quantify variation; proposes cloud computing, not fit reuse.
- Grep string: computational cost is usually mentioned as the main drawback
- How the inner folds are formed: fresh random inner folds (repeated stratified inner CV)
- Notes: Useful for history. Cites Bernau et al. as a way to cut cost (a bias correction, not fit sharing).

### Cawley & Talbot 2010
- Citation: Cawley and Talbot, "On over-fitting in model selection and subsequent selection bias in performance evaluation", JMLR 11:2079–2107, 2010.
- Link: https://jmlr.org/papers/v11/cawley10a.html
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/cawley2010.pdf (text: cawley2010.txt)
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Introduction: "such a nested cross-validation or 'double cross' (Stone, 1974)". Nested CV is recommended as an internal protocol, with no count of fits.
- Grep string: nested cross-validation or “double cross” (Stone, 1974)
- How the inner folds are formed: not stated
- Notes: Gives the "double cross" attribution to Stone 1974, same as Arlot & Celisse.

### Wainer & Cawley 2021
- Citation: Wainer and Cawley, "Nested cross-validation when selecting classifiers is overzealous for most practical applications", Expert Syst. Appl. 182:115222, 2021; arXiv:1809.09446.
- Link: https://arxiv.org/abs/1809.09446
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/wainer2021.pdf (text: wainer2021.txt)
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Introduction: nested CV has "much higher computational cost than the flat procedure". No count of fits and no reuse.
- Grep string: much higher computational cost than the flat procedure
- How the inner folds are formed: not stated
- Notes: Compares flat versus nested CV empirically on 115 data sets; the savings it proposes is to drop the inner loop altogether. The first downloaded file was a wrong arXiv id and was deleted; the paper was re-downloaded and read.

### Baumann & Baumann 2014
- Citation: Baumann and Baumann, "Reliable estimation of prediction errors for QSAR models under model uncertainty using double cross-validation", J. Cheminformatics 6:47, 2014.
- Link: https://doi.org/10.1186/s13321-014-0047-1
- Local copy: /private/tmp/claude-503/-Users-aschuler-Desktop-scratch/a4674e7b-6401-49b2-b9aa-fe59efad1697/scratchpad/pdfs/a/baumann2014.xml and baumann2014.txt
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Methods: inner loop uses LOO or LMO-CV with "50 different splits into validation and construction data"; outer loop test-set size varied separately.
- Grep string: different splits into validation and construction data
- How the inner folds are formed: fresh random inner folds (repeated random LMO splits)
- Notes: Inner and outer designs are studied as independent settings; the opposite of aligned folds.

### Arlot & Celisse 2010
- Citation: Arlot and Celisse, "A survey of cross-validation procedures for model selection", Statistics Surveys 4, 2010.
- Link: https://doi.org/10.1214/09-SS054
- Local copy: Paperpile: A/Arlot and Celisse 2010 - A survey of cross-validation procedures for model selection.pdf (text: arlot2010.txt in the download folder)
- Ideas touched: none
- Proposed verdict: not relevant
- Evidence: Section 5.1.1: CV risk of the full algorithm A′ "is called 'double cross' by Stone (1974)". Grep for nested, reuse, share found no computational discussion.
- Grep string: This procedure is called “double cross” by Stone (1974)
- How the inner folds are formed: not stated
- Notes: Confirms that "double cross" is Stone's term for CV of the whole choose-by-CV procedure.

### Filzmoser, Liebmann & Varmuza 2009 (and chemometrics double CV)
- Citation: Filzmoser, Liebmann, Varmuza, "Repeated double cross validation", J. Chemometrics 23:160–171, 2009.
- Link: https://doi.org/10.1002/cem.1225
- Local copy: none (paywalled, PDF needed). R package docs (mvr_dcv) read instead; not saved.
- Ideas touched: none seen
- Proposed verdict: not relevant (based on the package documentation and abstract only, so the verdict is provisional)
- Evidence: Package docs: outer split by `segments0` (default 4), inner CV by `segments` (default 10), repeated `repl` times. The two folding schemes are set independently.
- Grep string: additional CV in the training set
- How the inner folds are formed: fresh random inner folds (per docs; not read in the paper)
- Notes: Smit 2007 and Westerhuis 2008 were not located. Same pattern is expected.

### Stone 1974 and Stone 1977
- Citation: Stone, "Cross-validatory choice and assessment of statistical predictions", JRSS-B 36(2):111–147, 1974; Stone, "Asymptotics for and against cross-validation", Biometrika 64, 1977.
- Link: https://doi.org/10.1111/j.2517-6161.1974.tb00994.x
- Local copy: none (paywalled, PDF needed)
- Ideas touched: unknown
- Proposed verdict: not checked
- Evidence: Secondary only: Arlot & Celisse and Krstajic et al. both describe the "double cross" or "cross-validatory assessment of the cross-validatory choice" as nested leave-one-out. No source read here says Stone counts fits or notes the n(n−1)/2 symmetry.
- Grep string: n/a
- How the inner folds are formed: not stated (secondary: nested leave-one-out)
- Notes: Needs a first-hand read of the assessment section and the discussion.

### Geisser 1975, Mosier 1951
- Citation: Geisser, "The predictive sample reuse method with applications", JASA 70:320–328, 1975; Mosier, "The need and means of cross-validation. I. Problems and designs of cross-validation", Educ. Psychol. Meas. 11:5–11, 1951.
- Link: https://doi.org/10.1080/01621459.1975.10479865 (Geisser)
- Local copy: none (paywalled, PDF needed)
- Ideas touched: none seen
- Proposed verdict: not checked (Geisser); not relevant for nested CV (Mosier)
- Evidence: Krstajic et al. describe Geisser's method as "equivalent to V-fold cross-validation". Mosier's "double cross-validation" is the educational-psychology term for fitting on each of two samples and validating on the other (not recorded in a source I read; stated from background knowledge, to be verified).
- Grep string: n/a
- How the inner folds are formed: n/a
- Notes: Neither is likely to touch fit sharing.

## PDFs needed
- Stone 1974, JRSS-B 36:111–147, https://doi.org/10.1111/j.2517-6161.1974.tb00994.x. First-hand source for "cross-validatory assessment of cross-validatory choice" and the discussion section. A web search shows an instructor-hosted course copy at sites.stat.washington.edu/courses/stat527/s13/readings/Stone1974.pdf (Stone1977.pdf is next to it). I did not download it, because the brief bars unofficial copies. The coordinator may decide.
- Stone 1977, Biometrika 64:29–35, https://doi.org/10.1093/biomet/64.1.29. Same reason.
- Geisser 1975, JASA 70:320–328, https://doi.org/10.1080/01621459.1975.10479865.
- Filzmoser, Liebmann & Varmuza 2009, https://doi.org/10.1002/cem.1225. Needed to confirm that the inner folds are independent of the outer folds.
- Smit et al. 2007 and Westerhuis et al. 2008 (chemometrics double CV). Not located; citation details not verified.
- Mosier 1951.
- "Computational Considerations for Targeted Learning" (2017, eScholarship item 9kh0b9vm, https://escholarship.org/uc/item/9kh0b9vm). The PDF download returned empty. It came up for the full-text query "K(K-1)/2" "nested cross-validation", and it is on CV-SL / TMLE cost, so it matters for the main question.

## Leads for other slices
- Cao & Stringer 2026 (arXiv:2609.04126) is the strongest hit and should be verified first. Its forward and backward references may lead to more (it cites Bates et al. and probably LeDell et al.).
- OpenAlex has the titles "Fast Calculation of Gaussian Process Multiple-Fold Cross-Validation Residuals and their Covariances" (2024, J. Comput. Graph. Stat.) and "A New Formula for Faster Computation of the K-Fold Cross-Validation ... in Ridge Regression" (2024, IEEE Access). Both cite Bates et al. and treat pair-of-fold residuals. Not opened.
  - Coordinator check (search log C18, C19): both read on arXiv. Neither treats pairs of folds or nested CV. Not relevant.
- "Irredundant k-fold cross-validation" (Mach. Learn. Appl. 2026, doi 10.1016/j.mlwa.2026.101001) is about redundancy in training-set overlap, not fit reuse. Probably unrelated; abstract only.
- "Integration of nested cross-validation, automated hyperparameter optimization, high-performance computing" (NACHOS, Comput. Methods Programs Biomed. 2025) is about cost of nested CV by HPC. Abstract only.
- The Semantic Scholar snippet endpoint returned 429 for the whole session. Rerun the phrase queries from the brief later (or with a key) to cover full-text hits that OpenAlex missed. Rerun the Dinh & Aires forward-citation screening too.
