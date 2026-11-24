# PDFs needed

These sources were not read. Some are paywalled and not in the Paperpile library. Others are open, but the download failed or the page had a bot check, which we did not bypass. If you add them to Paperpile, a later pass can close the gaps.

## Received from the user and read (2026-10-29)

| Source | Result |
|---|---|
| Stone (1974), JRSS-B 36(2), 111–147, with discussion | Aligned nested leave-one-out on S\ij. No statement of sharing and no count. Verdict: aligned without sharing. |
| Coyle (2017), PhD dissertation, UC Berkeley | Split Sequential CV-TMLE reuses the super learner's fold fits. Verdict: mentions a related idea. |
| Cao (2026), MMath thesis, University of Waterloo | States the pair-sum step in words (proof of Proposition 1, p. 18). Verdict: documents it. |

## Medium priority

| Source | Link | Access | Why it matters |
|---|---|---|---|
| Airola, Pahikkala, Waegeman, De Baets & Salakoski (2011). An experimental comparison of cross-validation techniques for estimating the area under the ROC curve. CSDA 55(4), 1828–1844. | https://doi.org/10.1016/j.csda.2010.11.018 | Paywalled; repository copy returned HTTP 403 | Leave-pair-out CV. Check whether it counts pairs of held-out sets or treats nested leave-pair-out. |
| Pahikkala et al. (2008). Exact and efficient leave-pair-out cross-validation for ranking RLS. AKRR 2008. Also Pahikkala et al. (2012), Machine Learning 87. | https://doi.org/10.1007/s10994-012-5287-6 (2012) | Not found (2008); paywalled (2012) | Closed-form leave-pair-out and hold-out of many points. May mention nested CV. |
| Zheng, W. & van der Laan, M. J. (2011). Cross-validated targeted minimum-loss-based estimation. In van der Laan & Rose, Targeted Learning, Ch. 27. Springer. | https://doi.org/10.1007/978-1-4419-9782-1_27 | Paywalled (Springer; Berkeley may have access) | How the super learner inside CV-TMLE is cross-validated, and whether its folds can be the CV-TMLE folds. |
| Filzmoser, Liebmann & Varmuza (2009). Repeated double cross validation. J. Chemometrics 23, 160–171. | https://doi.org/10.1002/cem.1225 | Paywalled | Verdict "not relevant" rests on the package docs only. |
| Geisser, S. (1975). The predictive sample reuse method with applications. JASA 70, 320–328. | https://doi.org/10.1080/01621459.1975.10479865 | Paywalled | Early nested sample reuse. |
| Stone, M. (1977). Asymptotics for and against cross-validation. Biometrika 64, 29–35. | https://doi.org/10.1093/biomet/64.1.29 | Paywalled | Follow-up to Stone 1974. |

## Low priority (open, not read in this pass)

- van der Laan, Polley & Hubbard (2007). Super Learner. SAGMB 6. In `paperpile.bib` but no PDF in `All Papers/`. Polley & van der Laan (2010), UCB Biostat WP 266, is open.
- Balzer & Westling (2021), AJE; Naimi, Mishler & Kennedy (2023), AJE; Wong et al. (2019) on tuning a super learner.
- Westerhuis et al. (2008), Metabolomics 4; Smit et al. (2007), Anal. Chim. Acta; Mosier (1951), Educ. Psychol. Meas. 11.
- auto-sklearn (Feurer et al. 2015), H2O AutoML (LeDell & Poirier 2020), Bischl et al. (2012) Evolutionary Computation, Cawley & Talbot (2004) on efficient leave-one-out for kernel methods.
