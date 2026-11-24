# Summary: fit sharing in nested cross-validation

Search date: 2026-10-29. Updated the same day after the user supplied Stone 1974, Coyle 2017 and Cao 2026 (thesis). Five parallel searches covered nested CV classics, computational CV, semiparametric and causal methods, resampling, and software documentation. The coordinator read every passage cited below in the source. Details are in `annotated_bibliography.md` and `search_log.md`.

The question: when the inner CV folds for outer fold v are the remaining outer folds, the inner fits (v, j) and (j, v) train on the same data. Fitting each unordered pair once halves the tuning fits, L·K(K − 1)/2 instead of L·K(K − 1). Is this documented anywhere outside code?

## Known findings: confirmed

- **Bates, Hastie & Tibshirani 2024.** Algorithm 1 (p. 15, arXiv v4) runs the inner CV on the remaining outer folds, so the folds are aligned. Footnote 2 (p. 17) says nested CV "holds out 2 folds at a time". The paper does not mention fit sharing. The `nestedcv` help pages do not mention it either, so the sharing is in code only.
- **Dinh & Aires 2022.** Figure 2 (p. 3524) counts nsamp × (nsamp − 1) ordered folds. The paper does not mention the symmetry.
- **Bach et al. 2024.** Section 2.2 (p. 6) says on-fold tuning "takes K-times the calculation power" of full-sample tuning. This confirms the secondary summary. The paper does not clearly say how the inner folds are formed, and it does not mention sharing.
- **Stone 1974 (new check).** Stone's assessment of a cross-validatory choice is nested leave-one-out. It uses fits on S\ij, the sample without items i and j (Section 2, item V, p. 115). He does not say that one fit serves both orders, and he gives no count. For least squares he computes everything in closed form (Example 3.4).

## Answer

**Yes, by one author group, for estimating prediction error. No source documents it for tuning a cross-fit estimator.**

- Cao & Stringer (arXiv:2609.04126, September 2026) work on the Bates et al. nested CV. Section 2.4 (p. 5) gives the cost as LK(K + 1)/2 fits "after removing some redundant computations". Here L counts repetitions, and K(K + 1)/2 = K outer fits + K(K − 1)/2 pair fits. Their Eq. (10) sums over unordered fold pairs k < j.
- Cao's master's thesis (Waterloo, 2026) states the key step in words. In the proof of Proposition 1 (p. 18), the sum of the K inner CV errors "is equivalent to summing r̂_jk^te for all k < j". Each r̂_jk^te comes from one fit on all data except folds j and k. So one fit per unordered pair serves both inner CVs.
- Both are for error estimation at a fixed λ. Neither discusses nuisance tuning, cross-fit estimators or causal parameters.
- In the DML, CV-TMLE, super learner and stacking literature, no source states the sharing. Most of these sources, and all the software we checked except Bates's `nestedcv`, draw fresh inner folds. With fresh folds the sharing cannot occur.
- Some sources avoid the nested loop in other ways, with no pair sharing:
  - Coyle 2017 (Chapter 2): the "Split Sequential" CV-TMLE uses the super learner's own fold fits as the CV-TMLE fits. Only the ensemble weights see all the data, so the weights are not honest.
  - Ahrens et al. 2025: short-stacking fits the stacking weights on the cross-fit predictions. This cuts the cost from K × V × J to K × J.
  - Mnich et al. 2020: they compute the CV predictions once and bootstrap only the combining step.

**What looks new:** the sharing as a device to tune the nuisances of a cross-fit estimator, with L·K(K − 1)/2 fits over L tuning values. The halved count and the pair-sum step are not new: Cao & Stringer state them for error estimation.

## Limits

- "New" here means "not found in this search". It is not proof of absence.
- The Semantic Scholar full-text snippet search returned HTTP 429 for the whole run. The searchers used OpenAlex full-text search, which covers only part of the literature.
- The 463 papers that cite Bates et al. were screened by title and abstract keywords only. About twelve were read in full. Two of them, Ginsbourger & Schärer 2024 and Liland et al. 2024, looked like pair-of-fold work from their titles. They are not: both compute ordinary k-fold CV residuals in closed form.
- Some sources are still unread, mainly leave-pair-out CV (Airola et al. 2011; Pahikkala et al. 2008, 2012) and the CV-TMLE book chapter (Zheng & van der Laan 2011). `missing_pdfs.md` lists them.
