# Annotated bibliography

Search date: 2026-10-29. The coordinator read every quoted passage in the source text. Page numbers are PDF pages of the version named, unless the entry says "journal page".

**Idea 1, fit sharing:** with aligned folds, the inner fits (v, j) and (j, v) use the same training data, so L·K(K−1)/2 fits replace L·K(K−1).

The search also covered two jackknife ideas (ideas 2 and 3). At the user's request, those findings are removed from this file, from `search_log.md` and from `raw/`.

**Verdicts:** documents it; aligned without sharing; mentions a related idea; not relevant.

---

## 1. Documents it

### Cao & Stringer 2026
- **Citation:** Shuyang (Henry) Cao and Alex Stringer. "Fast Computation of Nested Cross-Validation for Penalized Regression." arXiv:2609.04126v2 [stat.CO], 7 Sep 2026.
- **Link:** https://arxiv.org/abs/2609.04126
- **Idea:** 1.
- **Verdict:** documents it (for the Bates et al. nested CV of prediction error, not for tuning a cross-fit estimator).
- **Evidence:** Section 2.4, p. 5: "The total complexity after removing some redundant computations is LK(K + 1)/2 model fits." Here L is the number of repetitions of nested CV, and K(K+1)/2 = K outer fits + K(K−1)/2 pair fits. Section 3, Eq. (10), p. 5, writes the nested CV point estimate as a sum over unordered fold pairs (k, j) with k < j. Appendix B, p. 15, counts K(K−1)/2 "double folds" residuals and K one-fold residuals.
- **Inner folds:** aligned (they follow Bates et al.).
- **Notes:** This paper states the halved count in prose and in an equation. It does not say in words why (k, j) and (j, k) give the same fit. The thesis below states that step. The paper also notes (p. 5) that tuning over λ repeats the whole nested CV for each λ. It does not discuss cross-fit estimators or causal parameters. It cites Bates et al. 2024.

### Cao 2026 (master's thesis)
- **Citation:** Shuyang (Henry) Cao. "On Fast Computation of Nested Cross-Validation." MMath thesis, University of Waterloo, 2026.
- **Link:** https://uwspace.uwaterloo.ca/items/96662776-8c92-445d-90db-d8b5dcbfc44e (read from the PDF the user supplied)
- **Idea:** 1.
- **Verdict:** documents it (same setting as the paper above).
- **Evidence:** Proof of Proposition 1 (Section 3.2), thesis p. 18: the sum of the K inner CV errors "is equivalent to summing r̂_jk^te for all k < j". Here r̂_jk^te is the residual vector on I_j ∪ I_k from one fit on all data except I_j ∪ I_k. So one fit for each unordered pair serves both inner CVs. Section 2.7, p. 8, repeats the LK(K + 1)/2 count. Section 3.3 (p. 25) counts K(K − 1)/2 double-fold residuals.
- **Inner folds:** aligned (Bates et al. scheme).
- **Notes:** This is the most explicit statement of idea 1 that we found. It is still a step inside a proof, for error estimation at fixed λ. It does not mention tuning nuisances or cross-fitting.

---

## 2. Aligned without sharing

### Stone 1974
- **Citation:** M. Stone. "Cross-validatory choice and assessment of statistical predictions" (with discussion). JRSS-B 36(2), 111–147 (1974).
- **Link:** https://doi.org/10.1111/j.2517-6161.1974.tb00994.x (read from the JSTOR PDF the user supplied)
- **Idea:** 1 (aligned folds only).
- **Verdict:** aligned without sharing.
- **Evidence:** Section 2, item V, journal p. 115. The assessment of the cross-validatory choice uses fits on S\ij, the sample with items i and j removed. Stone says it "involves a \"two-deep\" analysis".
- **Inner folds:** aligned (nested leave-one-out: the inner points are the remaining outer points).
- **Notes:** The notation S\ij is symmetric in i and j, but Stone does not say that one fit serves both (i, j) and (j, i), and he gives no count of fits. In Example 3.4 (pp. 121–122) the program DOUBLECROSS computes the nested assessment for least squares in closed form, so no refits are needed. In the discussion, A. G. Baker raises the computing cost. In his reply (p. 146), Stone says the CPU time is not much more than for standard methods.

### Bates, Hastie & Tibshirani 2024 (already known)
- **Citation:** Stephen Bates, Trevor Hastie, Robert Tibshirani. "Cross-validation: what does it estimate and how well does it do it?" JASA 119 (2024). arXiv:2104.00673v4, 18 Jul 2022.
- **Link:** https://arxiv.org/abs/2104.00673
- **Idea:** 1 (aligned folds only).
- **Verdict:** aligned without sharing.
- **Evidence:** Footnote 2, p. 17: nested CV "holds out 2 folds at a time, since this is what is computed internally". Algorithm 1, p. 15, calls the inner CV on {I_1, …, I_K} \ I_k, so the inner folds are the remaining outer folds. Each inner fit is written inside the outer loop with no caching. Section 6, p. 20, says nested CV uses about 1000 times more model fits than standard CV (with repetitions).
- **Inner folds:** aligned.
- **Notes:** The paper gives no fit count for one nested CV run and does not mention sharing. The package `nestedcv` shares the pair fits in code only (see the software entry below).

### Dinh & Aires 2022 (already known)
- **Citation:** Thi Lan Anh Dinh and Filipe Aires. "Nested leave-two-out cross-validation for the optimal crop yield model selection." Geoscientific Model Development 15, 3519–3535 (2022).
- **Link:** https://doi.org/10.5194/gmd-15-3519-2022
- **Idea:** 1 (ordered count).
- **Verdict:** aligned without sharing.
- **Evidence:** Figure 2 caption, journal p. 3524: "nfold = nsamp ×(nsamp −1) folds". Section 1, journal p. 3520, calls the scheme k × l-fold cross-validation with l = k − 1.
- **Inner folds:** aligned (leave-one-out outside and inside).
- **Notes:** Each fold has one test, one validation and n − 2 training points. The paper counts ordered pairs. It does not mention that the training set for (test i, validation j) equals the one for (test j, validation i).

---

## 3. Mentions a related idea

### Coyle 2017 (PhD dissertation)
- **Citation:** Jeremy Robert Coyle. "Computational Considerations for Targeted Learning." PhD dissertation, UC Berkeley, 2017. Chapter 2: "Computationally Efficient Cross-Validation in the Presence of Nuisance Parameters".
- **Link:** https://escholarship.org/uc/item/9kh0b9vm (read from the PDF the user supplied)
- **Idea:** 1 (reuse of super learner fold fits as cross-fit fits).
- **Verdict:** mentions a related idea.
- **Evidence:** Section 2.3, pp. 31–32 and Table 2.1. NestedSL draws new folds inside each training set, so the inner candidate learners run K² = 100 times for K = 10. The proposed Split Sequential method "uses split-specific learner fits and so only reuses the full sample for the weights". Section 2.3 (p. 33) uses these split-specific super learner fits as the initial estimates of a "Split Sequential" CV-TMLE.
- **Inner folds:** NestedSL: fresh. Split Sequential: the super learner's own CV folds are the CV-TMLE folds.
- **Notes:** This aligns the super learner folds with the CV-TMLE folds and reuses the fold fits, so it avoids the nested loop. The price is that the ensemble weights see the validation folds. It does not keep the procedure honest by an inner CV on the remaining folds, and it does not share pair fits.

### Bach, Schacht, Chernozhukov, Klaassen & Spindler 2024
- **Citation:** "Hyperparameter tuning for causal inference with double machine learning: a simulation study." CLeaR 2024, PMLR 236. arXiv:2402.04674v1.
- **Link:** https://arxiv.org/abs/2402.04674
- **Idea:** 1 (cost only).
- **Verdict:** mentions a related idea.
- **Evidence:** Section 2.2, p. 6, on tuning "on folds": "This approach takes K-times the calculation power of the other two."
- **Inner folds:** not clearly stated. The text says tuning uses the observations outside I_k "directly on the same partition (or fold)". It then calls the tuning and cross-fitting splits "overlapping, but independent". The DoubleML guide (below) splits each fold into fresh subfolds.
- **Notes:** This confirms the secondary summary about a factor of K. Two searchers read the inner folds as aligned and one as fresh. The coordinator reads them as fresh or unspecified. The paper does not mention sharing.

### Ahrens, Hansen, Schaffer & Wiemann 2025
- **Citation:** Achim Ahrens, Christian B. Hansen, Mark E. Schaffer, Thomas Wiemann. "Model averaging and double machine learning." Journal of Applied Econometrics (2025). arXiv:2401.01645v2, 27 Sep 2024.
- **Link:** https://arxiv.org/abs/2401.01645
- **Idea:** 1 (cost of the inner loop, and a way to avoid it).
- **Verdict:** mentions a related idea.
- **Evidence:** Section 3, p. 11: DDML with stacking has "a computational cost proportional to K × V × J". On p. 12 they say short-stacking costs only K × J, because it fits the stacking weights on the cross-fit out-of-fold predictions.
- **Inner folds:** fresh V-fold CV inside each cross-fit training set for conventional stacking; no inner loop for short-stacking.
- **Notes:** Short-stacking removes the inner loop. It does not share inner fits.

### ddml documentation: "Computational Benefits of Short-Stacking"
- **Citation:** Wiemann et al., `ddml` R package vignette.
- **Link:** https://thomaswiemann.com/ddml/articles/stacking.html
- **Idea:** 1 (avoids the inner loop).
- **Verdict:** mentions a related idea.
- **Evidence:** Vignette text: "short-stacking directly uses the out-of-sample predictions arising in the cross-fitting step".
- **Notes:** Software documentation version of Ahrens et al. No pair sharing.

### Mnich, Kitlas Golińska, Polewko-Klim & Rudnicki 2020
- **Citation:** "Bootstrap Bias Corrected Cross Validation applied to Super Learning." arXiv:2003.08342v1.
- **Link:** https://arxiv.org/abs/2003.08342
- **Idea:** 1 (cost of nested CV, and a way to avoid it).
- **Verdict:** mentions a related idea.
- **Evidence:** Section 1.3, p. 4: "The elementary predictions are computed only once". Section 1.2, p. 3, counts nested CV of a super learner as 110 runs of every learner.
- **Inner folds:** the nested scheme they avoid uses fresh inner folds.
- **Notes:** They reuse one set of CV predictions and bootstrap only the combining step. They do not share fits inside a nested loop.

### Joulani, György & Szepesvári 2015 (TreeCV)
- **Citation:** "Fast Cross-Validation for Incremental Learning." IJCAI 2015. arXiv:1507.00066v1.
- **Link:** https://arxiv.org/abs/1507.00066
- **Idea:** 1 (shared training data across folds).
- **Verdict:** mentions a related idea.
- **Evidence:** Section 3, p. 3: "the training sets Z \ Zi and Z \ Zj are almost identical".
- **Notes:** TreeCV shares partial models across the folds of one k-fold CV. It needs an incremental learner. It is not about nested CV.

### Cohen, Park, Simeone & Shamai 2024
- **Citation:** "Cross-Validation Conformal Risk Control." ISIT 2024. arXiv:2401.11974v2.
- **Link:** https://arxiv.org/abs/2401.11974
- **Idea:** 1 (name only).
- **Verdict:** mentions a related idea (weak).
- **Evidence:** Eq. (37), p. 8, in the proof material: defines an "augmented leave-two-folds-out (L2O) set".
- **Notes:** Leave-two-folds-out sets appear only in an exchangeability proof. There is no fit count and no sharing.

---

## 4. Not relevant (checked, with the place checked)

### Papers
| Source | Link | Where checked | Inner folds | Why not relevant |
|---|---|---|---|---|
| Varma & Simon 2006, BMC Bioinformatics 7:91 | https://doi.org/10.1186/1471-2105-7-91 | Methods (full text, Europe PMC) | fresh | Two CV loops; no reuse or count. |
| Cawley & Talbot 2010, JMLR 11 | https://jmlr.org/papers/v11/cawley10a.html | Full text | not stated | Recommends nested CV; no count. |
| Krstajic et al. 2014, J Cheminform 6:10 | https://doi.org/10.1186/1758-2946-6-10 | Full text | fresh (repeated) | Cost noted as main drawback; suggests parallel computing. |
| Wainer & Cawley 2021, ESWA 182 | https://arxiv.org/abs/1809.09446 | Full text | not stated | Cost noted; no count or reuse. |
| Baumann & Baumann 2014, J Cheminform 6:47 | https://doi.org/10.1186/s13321-014-0047-1 | Methods | fresh (random LMO splits) | No reuse. |
| Arlot & Celisse 2010, Stat Surveys 4 | https://doi.org/10.1214/09-SS054 | Section 5.1.1 (Paperpile PDF) | not stated | Defines "double cross"; no computation. |
| Li 2023, JAIR; Hawinkel et al. 2023, Am Stat | https://doi.org/10.1613/jair.1.13974 ; https://arxiv.org/abs/2302.05131 | Full text | follow Bates et al. | Cite Bates et al. nested CV; no count or sharing. |
| Bischl et al. 2023, WIREs DMKD (HPO review) | https://arxiv.org/abs/2107.05847 | Section 4.4, Fig. 10 | fresh | Nested resampling with new inner CV. |
| Izbicki 2013, ICML | http://proceedings.mlr.press/v28/izbicki13.pdf | Full text | n/a | Fast k-fold CV by merging models; no nesting. |
| Ginsbourger & Schärer 2024, JCGS | https://doi.org/10.1080/10618600.2024.2353633 (read: arXiv:2101.03108v3) | Section 1 (p. 2), where Bates et al. is cited; keyword search of full text | n/a | Closed-form multiple-fold CV residuals for Gaussian processes, and their covariances. Bates et al. is cited only for what CV estimates. No nested CV and no fits with two folds out. |
| Liland, Skogholt & Indahl 2024, IEEE Access 12 | https://doi.org/10.1109/ACCESS.2024.3357097 (read: arXiv:2211.15128v2) | Abstract and Section I (p. 1), Section II (p. 3); keyword search of full text | n/a | Exact k-fold CV residuals for ridge regression "without model refitting" (abstract, p. 1). The "pairs" are pairs of samples in one segment (p. 3). Bates et al. is cited only in a list of recent work. No nested CV. |
| Rad & Maleki 2020; Beirami et al. 2017; Giordano et al. 2019; Wilson et al. 2020; Krueger et al. 2015; RLScore (Pahikkala & Airola 2016) | see `raw/slice_b.md` | Keyword search of full text | n/a | Approximate or fast CV; no nested CV or fit sharing. |
| Levy 2018, CV-TMLE implementation | https://arxiv.org/abs/1811.04573 | Section 3 | not stated | No nested cost or reuse. |
| Chernozhukov et al. 2018, Econometrics J 21 | https://doi.org/10.1111/ectj.12097 | Full text (Paperpile PDF) | not stated | Tuning only as "tenfold cross-validation" in an example. |
| Zheng & van der Laan 2010, UCB WP 273 | https://biostats.bepress.com/ucbbiostat/paper273/ | Full text (Paperpile PDF) | not stated | Super learner as initial estimator; no fold rules. |
| Zivich & Breskin 2021, Epidemiology 32 | https://doi.org/10.1097/EDE.0000000000001332 | Discussion (Paperpile PDF) | n/a | Notes that tuning inside cross-fitting is costly. |
| Phillips et al. 2023, IJE | https://doi.org/10.1093/ije/dyad023 | Full text (Paperpile PDF) | n/a | Choice of V; no nesting. |
| Newey & Robins 2018; McClean et al. 2024 | https://arxiv.org/abs/1801.09138 ; https://arxiv.org/abs/2403.15175 | Full text | n/a | "Double cross-fitting" means separate samples for two nuisances. |
| Ellul et al. 2024, Stat Med | https://arxiv.org/abs/2405.15242 | Methods | not stated | SL with 10-fold CV inside cross-fitting; no fold rules or reuse. |
| arXiv:2601.01471 (DML with additive IVs) | https://arxiv.org/abs/2601.01471 | Algorithm E.1 | fresh | "Nested cross-fitting" means a different thing. |
| Jacob 2020 | https://arxiv.org/abs/2007.02852 | Keyword search | n/a | Cross-fitting and averaging; no tuning reuse. |
| McGrath & Mukherjee (Annals, submitted) | https://arxiv.org/abs/2212.14857 | Keyword search | n/a | Theory of nuisance tuning; no computation. |

### Software documentation
| Package page | Link | Inner folds | Why not relevant |
|---|---|---|---|
| R `nestedcv` (Bates), README and help | https://github.com/stephenbates19/nestedcv | not stated | Help says the helper "Randomly assigns folds and does one iteration of nested cross-validation". No word on sharing. The sharing is in code only (already known). |
| scikit-learn nested CV example | https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html | fresh (`inner_cv = KFold(...)`) | No reuse. |
| mlr3 book, Chapter 4 | https://mlr3book.mlr-org.com/chapters/chapter4/hyperparameter_optimization.html | fresh | Counts 3 × 4 × 5² = 300 trainings; no reuse. |
| `rsample::nested_cv` | https://rsample.tidymodels.org/reference/nested_cv.html | fresh ("further resamples within each split") | No reuse. |
| caret training guide | https://topepo.github.io/caret/model-training-and-tuning.html | user-supplied (`index`, `indexOut`) | No nested scheme described. |
| sl3 `Lrnr_sl` (`cv_control`) | https://tlverse.org/sl3/reference/Lrnr_sl.html | user-choosable | Says it is "Intended for use in a nested cross-validation scheme"; nothing on alignment or reuse. |
| SuperLearner `CV.SuperLearner` | https://rdrr.io/cran/SuperLearner/man/CV.SuperLearner.html | user-choosable (`innerCvControl`) | Folds per outer fold can be set; no alignment or reuse discussed. |
| DoubleML guide, tuning | https://docs.doubleml.org/stable/guide/learners.html | fresh ("split up into 5 subfolds") | No reuse or cost statement. |
| EconML model selection | https://www.pywhy.org/EconML/spec/model_selection.html | n/a | CV-based selection "will be done once" on the full sample. |
| R `nestedcv` (Lewis et al.), CRAN vignette | https://cran.r-project.org/web/packages/nestedcv/vignettes/nestedcv.html | fresh (10 × 10 default) | No reuse. |

---

## 5. Not checked (no PDF, or wrong file)

See `missing_pdfs.md`. On 2026-10-29 the user supplied Stone 1974, Coyle 2017 and the Cao thesis. They are now read and listed above. The main sources still unread are Airola et al. 2011, Pahikkala et al. 2008 and 2012, and Zheng & van der Laan 2011 (book chapter).
