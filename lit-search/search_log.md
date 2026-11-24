# Search log

Date of all searches: 2026-10-29.
Coordinator: one Claude session. Searchers: five Claude subagents (Sonnet, medium effort), one for each slice, run in parallel from 16:40 to about 16:50 local time. The search also covered two jackknife ideas. At the user's request, their records are removed: slice (d), which searched the jackknife and resampling literature, and the jackknife entries in the other slices.
The full brief that each searcher received is in `raw/brief_for_subagents.md`. The slice reports are in `raw/slice_a.md`, `raw/slice_b.md`, `raw/slice_c.md` and `raw/slice_e.md`.

## Slices

| Slice | Scope |
|-------|-------|
| a | Nested and double CV, model-selection classics: Stone 1974, Geisser 1975, Varma & Simon 2006, Cawley & Talbot 2010, Krstajic et al. 2014, Wainer & Cawley 2021, chemometrics double CV, k × l-fold CV, Bates et al. 2024 and the papers that cite it, Dinh & Aires 2022. |
| b | Computational CV: closed-form and approximate CV, leave-pair-out CV, model reuse across folds (TreeCV, algebraic classifiers), AutoML and HPO systems. |
| c | Semiparametric and causal: DML and tuning for DML, CV-TMLE, Super Learner guides, double cross-fitting, variance over repeated splits, ddml short-stacking. |
| e | Software documentation: scikit-learn, mlr3, tidymodels, caret, sl3/origami/tmle3, SuperLearner, DoubleML, EconML, ddml, the two R `nestedcv` packages. |

## Databases and tools

- Paperpile library (`paperpile.bib` and `All Papers/`), checked first in every slice.
- arXiv (direct PDF download), Europe PMC REST full text, JMLR, PMLR, Copernicus (GMD), publisher pages where open.
- Semantic Scholar Graph API. The snippet (full-text) endpoint returned HTTP 429 for all five searchers during the whole run, so no snippet search succeeded. The searchers used the OpenAlex API (`search`, `filter=cites:`, `filter=fulltext.search:`) and web search instead.
- Web search (Claude WebSearch tool) and page fetches (WebFetch).
- Google Scholar was not usable from the agents (blocked or not tried after the API route worked).

## Limits of the search

- No Semantic Scholar full-text snippet search ran. OpenAlex full-text search covers only part of the literature.
- Forward citations of Bates et al. (463 in OpenAlex) were screened by title and abstract keywords. About twelve were opened (entries C19 and the slice reports).
- Forward citations of Dinh & Aires 2022 were not screened.
- Paywalled sources not in the Paperpile library were not read. They are listed in `missing_pdfs.md`.
- Two pages were behind bot checks (UWSpace thesis page; one eScholarship dissertation). They were not bypassed. The user later supplied the thesis PDF, and Stone 1974 and Coyle 2017 (entries C14 to C16).

## Coordinator queries and actions

| # | Date | Database / tool | Query or action | Result |
|---|------|-----------------|-----------------|--------|
| C1 | 2026-10-29 | Paperpile `paperpile.bib` (title and author regex) | Titles of the key papers in all five slices | Found: Chernozhukov 2018, Newey & Robins 2018, Zivich & Breskin 2021, Zheng & van der Laan 2010, Phillips 2023, Laan 2007 (bib only), Arlot & Celisse 2010, Dudoit & van der Laan 2005. Not found: Bates et al. 2024, Bach et al. 2024, Varma & Simon 2006, Cawley & Talbot 2010, Stone 1974, and others. |
| C2 | 2026-10-29 | arXiv | Download arXiv:2104.00673 (v4, 18 Jul 2022) | Read Algorithm 1 (p. 15), footnote 2 (p. 17), Section 6 (p. 20). |
| C4 | 2026-10-29 | arXiv | Download arXiv:2402.04674 (v1) | Read Section 2.2 (p. 6). |
| C5 | 2026-10-29 | WebSearch (standard) | `"nested cross-validation" "same folds" inner outer fits reused "K(K-1)/2"` | 10 results; tutorials and package pages only; no statement of the sharing. |
| C6 | 2026-10-29 | WebSearch (extended) | `nested cross-validation inner folds equal outer folds each model fit on all but two folds computed once shared` | 10 results; no source states the sharing. |
| C7 | 2026-10-29 | Check of slice (a) download | `pdfs/a/dinh2022.txt` was Bessenbacher et al. (CLIMFILL), not Dinh & Aires | Told slice (a) to fetch the correct paper. |
| C8 | 2026-10-29 | arXiv | Download arXiv:2609.04126 (v2, 7 Sep 2026), Cao & Stringer | Read Sections 2.4 and 3 (Eq. 10) and Appendix B. Confirmed the only "documents it" hit. |
| C9 | 2026-10-29 | Copernicus (via slice a file) | Dinh & Aires, GMD 15, 3519 | Read Figure 2 caption (p. 3524) and Section 1 (p. 3520). |
| C10 | 2026-10-29 | UWSpace | Cao master's thesis landing page | Bot check page. Not bypassed. Listed in `missing_pdfs.md`. |
| C11 | 2026-10-29 | arXiv | Leads from slices: 2007.02852 (Jacob 2020), 2212.14857 (McGrath & Mukherjee) | Both read by keyword search. Not relevant. |
| C12 | 2026-10-29 | eScholarship | Coyle 2017 dissertation, `qt9kh0b9vm.pdf` | Server returned an error page. Listed in `missing_pdfs.md`. |
| C13 | 2026-10-29 | Local text of all slice downloads | Re-located every quote cited in `annotated_bibliography.md` in the saved source text | All found, with page numbers. Corrections: the BBC-CV paper is by Mnich et al. (Rudnicki is last author); the Bach et al. passage is in Section 2.2, not Section 3. |
| C14 | 2026-10-29 | PDF from user (JSTOR) | Stone 1974 with discussion: searched for two-deep, S\ij, pairs, symmetry, computation | Section 2 item V (p. 115), Example 3.4 (pp. 121–122), Baker discussion, Stone reply (p. 146). No sharing or count. |
| C15 | 2026-10-29 | PDF from user (UWSpace) | Cao 2026 MMath thesis: searched for redundant, k < j, double folds | Proof of Proposition 1 (p. 18) states the pair-sum step. Sections 2.7 (p. 8) and 3.3 (p. 25) give the counts. |
| C16 | 2026-10-29 | PDF from user (eScholarship) | Coyle 2017 dissertation: searched for nested, SplitSequential, reuse, CV-TMLE, origami | Section 2.3 (pp. 31–33), Table 2.1. Related idea only. |
| C18 | 2026-10-29 | Paperpile `paperpile.bib`; OpenAlex `search` | The two slice (a) leads that cite Bates et al.: Ginsbourger & Schärer (JCGS 2024) and Liland et al. (IEEE Access 2024) | Not in Paperpile. OpenAlex gave the DOIs and the arXiv versions 2101.03108 and 2211.15128. |
| C19 | 2026-10-29 | arXiv | Download 2101.03108v3 (3 Jun 2023) and 2211.15128v2 (8 Feb 2024, journal ref IEEE Access 12, 17349–17368). Searched for Bates, nested, pair, two folds, reuse, refit, share | Both cite Bates et al. in the introduction only. Neither has nested CV or fits with two folds out. In Liland et al., "pairs" are pairs of samples. Not relevant. |

## Slice a: Nested and double CV, model-selection classics

| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| a1 | 2026-10-29 | Paperpile library (ls, grep on paperpile.bib) | Stone, Geisser, Varma, Cawley, Krstajic, Wainer, Filzmoser, Baumann, Westerhuis, Smit, Bates, Dinh, Mosier | Only Arlot & Celisse 2010 present (plus unrelated Stone 1982). All others absent. |
| a2 | 2026-10-29 | arXiv / JMLR / GMD direct download | Bates 2104.00673, Cawley & Talbot JMLR 11, Wainer & Cawley arXiv:1809.09446, Dinh & Aires GMD 15, 3519 | Downloaded and searched with pdftotext. First guess for Dinh (gmd-15-4569) was the wrong paper (CLIMFILL); deleted and replaced. |
| a3 | 2026-10-29 | Europe PMC REST (DOI lookup, fullTextXML) | Varma & Simon 2006; Krstajic et al. 2014; Baumann & Baumann 2014 | Full texts retrieved (publisher site blocked by Cloudflare). |
| a4 | 2026-10-29 | Semantic Scholar snippet/search API | 7 phrase queries (nested CV "same folds"; leave two folds out; K(K-1)/2 models; inner reuses outer folds; computational savings shared fits; double CV cost; k x l-fold CV) | All returned HTTP 429 after retries. Nothing obtained from Semantic Scholar. Replaced by OpenAlex (rows 5-7). |
| a5 | 2026-10-29 | OpenAlex `filter=cites:W3146796711` | Forward citations of Bates et al. | 463 citing works, titles and abstracts screened by keyword. About 10 opened or checked. |
| a6 | 2026-10-29 | OpenAlex `fulltext.search` | `"leave-two-folds-out"` | 7 hits. Relevant: Cross-Validation Conformal Risk Control. Rest are light-field image quality papers. |
| a7 | 2026-10-29 | OpenAlex `fulltext.search` | `"K(K-1)/2" "nested cross-validation"` | 35 hits. Relevant: Cao & Stringer 2026 (Fast Computation of Nested CV); "Computational Considerations for Targeted Learning" (2017, no PDF). |
| a8 | 2026-10-29 | OpenAlex `fulltext.search` | `"leave two folds out" "nested cross-validation"` | 0 |
| a9 | 2026-10-29 | OpenAlex `fulltext.search` | `"inner folds" "outer folds" "same partition"` | 15, all applied ML papers, not screened further |
| a10 | 2026-10-29 | OpenAlex `fulltext.search` | `"nested cross-validation" "same folds"` | 258, top 12 titles are applied papers or Bates; noise |
| a11 | 2026-10-29 | OpenAlex `fulltext.search` | `"double cross-validation" "computational cost" "same folds"` | 0 |
| a12 | 2026-10-29 | OpenAlex `fulltext.search` | `"nested cross-fitting" "same folds"` | 1 (unrelated DML paper, not opened) |
| a13 | 2026-10-29 | WebSearch | Wainer & Cawley 2021 arXiv id | arXiv:1809.09446 |
| a14 | 2026-10-29 | WebSearch | Stone 1974 "double cross" pdf | Found only an instructor-hosted copy at a university course site (not downloaded, see PDFs needed). |
| a15 | 2026-10-29 | WebSearch | Filzmoser Liebmann Varmuza repeated double cross validation | Abstract and R-package docs only. |
| a16 | 2026-10-29 | WebFetch | rdrr.io chemometrics `mvr_dcv` docs | Inner and outer segments set by separate arguments; no sharing mentioned. |
| a17 | 2026-10-29 | WebSearch | nested CV "inner folds" same as "outer folds" reuse fits K(K-1)/2 | Nothing relevant. |
| a18 | 2026-10-29 | WebSearch | "k x l-fold cross-validation" nested | Nothing relevant (generic tutorials). |

## Slice b: Computational CV

| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| b1 | 2026-10-29 | Semantic Scholar snippet API | nested CV leave-two-folds-out shared fits; nested CV K(K-1)/2 number of model fits; nested CV reuse models inner outer loop; leave-pair-out CV RLS nested efficient | HTTP 429 on every attempt (about 12 tries with backoff). No results. |
| b2 | 2026-10-29 | Semantic Scholar snippet API | (script retry with 10 s backoff, 2 queries) | still 429 |
| b3 | 2026-10-29 | Paperpile bib grep | pahikkala, airola, joulani, izbicki, krueger, giordano, rad/maleki, beirami, cawley, erickson, ledell, feurer, bischl, nested | Only Krueger & Tian and Izbicki & Lee (unrelated). No target is in the library. |
| b4 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "leave-two-folds-out" | 0 |
| b5 | 2026-10-29 | OpenAlex fulltext | "leave-two-folds-out" | 7 (all image-quality papers, plus Cross-Validation Conformal Risk Control 2024) |
| b6 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "K(K-1)/2" | 35; hit: Cao & Stringer 2026; also Coyle thesis 2017 |
| b7 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "inner folds" "outer folds" reuse "same models" | 17, all applied papers |
| b8 | 2026-10-29 | OpenAlex fulltext | "nested cross-validation" "pairs of folds" | 41; hit: Cao & Stringer 2026; rest applied |
| b9 | 2026-10-29 | OpenAlex fulltext | "leave-two-out" "nested cross-validation" "number of fits"; "same training set" inner outer "fitted once" | 0, 0 |
| b10 | 2026-10-29 | WebSearch | Pahikkala leave-pair-out RLS efficient nested CV | Pahikkala sparse-RLS 2012, Airola 2011 abstract. No nested CV. |
| b11 | 2026-10-29 | WebSearch | "Computational Considerations for Targeted Learning" 2017 | Coyle thesis (SplitSequential avoids nested CV); Levy 2018 CV-TMLE |
| b12 | 2026-10-29 | WebSearch | Airola 2011 leave-pair-out AUC pdf | Only paywalled / 403 repository copies; PDF needed |
| b13 | 2026-10-29 | WebSearch (extended) | nested CV inner folds are remaining outer folds, shared, halves computation | Nothing relevant (generic leakage pages) |
| b14 | 2026-10-29 | WebSearch | efficient nested CV computational shortcut reuse fitted models | Cao & Stringer 2026; Waterloo master's thesis (Cao); fast CV for kernel PLS (arXiv 2401.13185); SVM seeding (AAAI) |
| b15 | 2026-10-29 | WebSearch | Izbicki algebraic classifiers; Pahikkala exact efficient LPO | metadata only |
| b16 | 2026-10-29 | arXiv/JMLR/PMLR PDF download + pdftotext + grep | Cao&Stringer 2609.04126; Levy 1811.04573; Rad&Maleki 1801.10243; Beirami 1701.04112; Giordano 1806.00550; Wilson 2003.00617; Bischl 2107.05847; Bach 2402.04674; Krueger JMLR 2015; Joulani arXiv 1507.00066; Izbicki ICML 2013 + supp; RLScore JMLR 16-470 | grep for nested, reuse, share, cache, leave-two, K(K-1)/2, same folds, aligned, jackknife |

## Slice c: Semiparametric and causal inference

| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| c1 | 2026-10-29 | arXiv download + pdftotext | Bach et al. 2024 (2402.04674), grep factor/nested/on-folds/cost | read Sec. 3 sample splitting; hit |
| c2 | 2026-10-29 | arXiv download | Ahrens et al. (2401.01645), grep nested/short-stack/computational | read Sec. 3; hit |
| c3 | 2026-10-29 | arXiv download | McClean et al. 2024 (2403.15175), grep nested/same fold/tuning/cost | no nested CV, no sharing |
| c4 | 2026-10-29 | Paperpile PDFs | Chernozhukov 2018, Zheng & van der Laan 2010, Phillips 2023, Newey & Robins 2018, Zivich & Breskin 2021, Dudoit & van der Laan 2005: grep nested/tuning/cross-valid/computational/reuse | only Zivich & Breskin touch cost; Dudoit not grepped in depth |
| c5 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-fitting+super+learner+computational+cost | HTTP 429 (all retries) |
| c6 | 2026-10-29 | Semantic Scholar snippet API | cross-validated+TMLE+super+learner+nested+cross-validation+folds | HTTP 429 |
| c7 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-fitting+tuning+folds+double+machine+learning | HTTP 429 |
| c8 | 2026-10-29 | Semantic Scholar snippet API | nested+cross-validation+same+folds+reuse+fits+leave-two-folds-out | HTTP 429 (several retries over ~5 min). Snippet API unusable this session |
| c9 | 2026-10-29 | WebSearch | "nested cross-fitting" OR "nested cross-validation" super learner within cross-fitting TMLE computational cost | Rudnicki BBC-CV, Ellul 2024, no hit on idea |
| c10 | 2026-10-29 | WebSearch | CV-TMLE super learner inner CV folds same as CV-TMLE folds, vdL & Rose ch. 27 | SuperLearner innerCvControl doc; book chapter text not found |
| c11 | 2026-10-29 | WebSearch | Coyle 2017 dissertation Computational considerations for targeted learning | eScholarship item 9kh0b9vm (author unconfirmed); PDF fetch returned empty |
| c12 | 2026-10-29 | WebSearch | Balzer Westling Demystifying statistical inference ... | AJE 2021 (kwab200), not 2023; no nested detail found |
| c14 | 2026-10-29 | WebSearch | tlverse sl3 CV-TMLE cross-validated super learner nested origami same folds | sl3 docs: cv_control for nested CV; no sharing statement |
| c15 | 2026-10-29 | OpenAlex title_and_abstract | "nested cross-fitting" | 6 results; none on tuning |
| c16 | 2026-10-29 | OpenAlex title_and_abstract | "short-stacking" | 1019 junk (fuel cells); no use |
| c17 | 2026-10-29 | OpenAlex title_and_abstract | "double cross-fitting" "super learner" | 1: Pharm Stat 2025 doi 10.1002/pst.70022 (unread) |
| c18 | 2026-10-29 | WebSearch | "nested cross-fitting" nuisance selection tuning inside cross-fitting folds DML | arXiv 2601.01471 (different meaning of nested), DoubleML tune_on_folds |
| c19 | 2026-10-29 | WebFetch | DoubleML R refman: tune_on_folds, n_folds_tune | quoted below |
| c20 | 2026-10-29 | arXiv download | Ellul et al. 2405.15242, Rudnicki 2003.08342, 2601.01471: grep nested/inner/reuse | see sources |

## Slice e: Software documentation

| # | Date | Database / tool | Query or action | Result count / note |
|---|------|-----------------|-----------------|---------------------|
| e1 | 2026-10-29 | WebFetch | github.com/stephenbates19/nestedcv README | README only says method from paper, two vignettes; no folds or sharing text |
| e2 | 2026-10-29 | curl | raw.githubusercontent.com/stephenbates19/nestedcv man/nested_cv.Rd, man/nested_cv_helper.Rd, vignettes/highd_logistic.Rmd | help pages say "Randomly assigns folds and does one iteration"; no sharing text |
| e3 | 2026-10-29 | curl | scikit-learn: auto_examples plot_nested_cross_validation_iris, modules/cross_validation, modules/ensemble, modules/grid_search | grepped for nested, reuse, cache, cost |
| e4 | 2026-10-29 | curl | mlr3book chapter4 hyperparameter_optimization (4.3 Nested Resampling), chapter10 | cost sentence found |
| e5 | 2026-10-29 | curl | rsample reference nested_cv; stacks articles/basics; caret model-training-and-tuning, trainControl | no reuse/sharing text; caret index/indexOut found |
| e6 | 2026-10-29 | curl | tlverse sl3 reference Lrnr_sl, Lrnr_cv, CV_lrnr_sl (cv_sl URL 404); origami make_folds, cross_validate; tmle3 reference tmle3, tmle3_Update; handbook sl3, origami, tmle3 | grepped for nested, cv_fit, reuse; no statement that CV-TMLE reuses SL CV fits |
| e7 | 2026-10-29 | curl | SuperLearner CV.SuperLearner (rdrr.io) | innerCvControl docs |
| e8 | 2026-10-29 | curl | docs.doubleml.org guide/learners.html (tuning), guide/resampling.html; docs.doubleml.org/r articles/learners | tune_on_folds paragraph |
| e9 | 2026-10-29 | curl+pdftotext | arXiv 2402.04674 Bach et al. 2024 | K-times sentence found |
| e10 | 2026-10-29 | curl | pywhy.org EconML econml.dml.DML, spec/model_selection | model_y auto, cv, mc_iters text |
| e11 | 2026-10-29 | curl | thomaswiemann.com/ddml: index, articles/stacking, stacking_diagnostics, repeated_resampling, reference/ddml_plm | short-stacking cost text, fitted/splits args |
| e12 | 2026-10-29 | curl | github.com/aahrens1/ddml README; ddml.sthlp (404 on main) | README thin; no Stata help text retrieved |
| e13 | 2026-10-29 | curl+pdftotext | arXiv 2401.01645 Ahrens et al. 2024 Model Averaging and DML | cost K x V x J text |
| e14 | 2026-10-29 | curl | cran nestedcv (Lewis et al.) vignette | inner fold description |
