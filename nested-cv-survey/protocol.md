# Protocol: nested cross-validation and fit reuse in public research code

Protocol version 1, 2026-11-23. I wrote this file before any unit of the survey was read. Changes after that go in the section "Deviations" at the end, with a date and a reason.

This survey is separate from the October 2026 surveys (`../code-survey/`, `../lit-search/`). It has its own question, rubric, frame and gold set. It reuses some October repositories only as gold items (section 7), and it does not change any October file.

## 1. Question and estimands

The paper claims that aligned nested cross-validation with fit reuse is rare. This survey estimates how often research code that does nested CV (for any purpose: model selection, error estimation, cross-fitting) aligns its inner folds with its outer folds, and how often it reuses inner fits across outer folds.

The rubric (`rubric.md`, version 1) gives each unit one summary class:

| Class | Meaning |
|---|---|
| A | No CV |
| B | CV, not nested |
| C | Nested only through a default holdout of a learner |
| D | Nested, not aligned |
| E | Aligned or partially aligned, no reuse |
| F | Reuse of inner fits across outer folds |

Estimands, as counts in the sample (section 8):

- Primary: the share of class F among units with their own inner level, F / (D + E + F).
- Secondary: the share of classes E or F on the same denominator (how often the folds are aligned at all).
- Also reported: F / (C + D + E + F), the share of nested units among in-scope units, and the full class distribution.
- For each class F unit: Q5 (does the paper mention the reuse).

## 2. Rubric

`rubric.md`, version 1. The reader answers Q1 to Q4 for each unit. The adjudicator answers Q5 for each unit with reuse.

## 3. Frame

The frame is the archive of Papers with Code links between papers and code: Hugging Face dataset `pwc-archive/links-between-paper-and-code`, 300,161 rows (checked 2026-11-23). Papers with Code closed in July 2025, so the frame covers papers linked up to that date. `frame/pwc_links.parquet` is the copy used, and `frame/frame_source.json` gives its source and checksum.

- Unit: one GitHub repository, at the head of its default branch on the day it is fetched (the commit SHA is recorded). A repository that is linked to more than one paper is one unit.
- In scope: the repository exists and is public, it is not a fork, GitHub reports Python or R as its primary language, and at least one file passes the file filter (section 4). The unit must have at least one linked paper with primary category in `stat.*`, `econ.*` or `q-bio.*`. Other repositories are excluded with a reason code: `E-missing`, `E-fork`, `E-lang`, `E-nofiles`, `E-category`.

## 4. Retrieval and file filter

- Fetch: `git fetch --depth 1 --filter=blob:limit=1m` of the default-branch head; record the SHA.
- Keep files with extension `.py`, `.ipynb`, `.R`, `.r`, `.Rmd`, `.rmd`, `.qmd`.
- Drop any path with a component in: `.git`, `venv`, `.venv`, `env`, `.env`, `site-packages`, `node_modules`, `third_party`, `third-party`, `vendor`, `external`, `build`, `dist`, `__pycache__`, `.ipynb_checkpoints`, `renv`, `packrat`, `.tox`, `.eggs`.
- Drop files larger than 1,000,000 bytes.
- Packing for the reader: one text with a header line `=== <path> ===` before each file, files in path order. For notebooks, only the source of code cells, with a line `# cell N` before each. Downloaded code is never run.

## 5. Sampling

1. Order: the unique in-frame GitHub repository URLs, sorted, then shuffled with `random.Random(20261126)`.
2. Units are taken in this order. A repository that is out of scope (section 3) is logged and the next one is taken.
3. Sample: the first 50 in-scope units. There is no further sampling.
4. The final count and the reason for each exclusion are in `search_log.csv`.

## 6. Reading and adjudication

1. Reader: Claude Haiku 5.5 (`claude-haiku-5-5`) through the Message Batches API, with the text of `rubric.md` as the system prompt and the packed unit as the user message. The answer uses structured output with the JSON format of the rubric.
2. Two reads per unit, made independent as far as possible: read A gets the files in path order, read B gets them in a random order (seed: the unit's SHA). The effort setting is chosen on the gold dev set (section 7) and fixed before the gold test run.
3. Units larger than the reader's context get an agent read (Claude Sonnet 5.5 with file tools) instead.
4. Adjudication by Claude Sonnet 5.5 (`claude-sonnet-5-5`), which reads the unit and both answers, when: either read says `unclear` on Q1 to Q4; or the two reads give different summary classes.
5. Lead check: the lead (Claude Opus, with file tools) reads every unit where any read or the adjudicator says Q3 `yes` or `partial`, or Q4 `explicit` or `implicit`. The lead's answer is final. For units with reuse, the lead reads the linked paper (with appendix and supplement) and answers Q5.
6. A random 10% of the units that both reads put in class A or B, and a random 10% of class D, are read again by the lead, to check for missed nested or aligned code. Disagreements are reported.

## 7. Gold set

The gold set is in `gold/`. `gold/README.md` describes it, with the counts, the scoring rules and the items that need the author's decision. In short:

- Real items (39): known reuse positives, October units, repositories found by search, and repositories with no CV.
- Synthetic items: 64 routines that cover every reuse mechanism in the rubric, aligned designs without reuse, partial alignment, default holdouts and hard negatives. Each routine appears in two arms:
  - `replace_cv_host` (main arm): the routine replaces the single-level CV routine of a real repository that does CV, in that repository's style. The reader must find it among real CV code.
  - `nocv_host`: the routine is added to a real repository with no CV. Comparing the arms shows how much an easy setting overstates recall.
  Host repositories are screened so that their other code does not change any label.
- Labels: synthetic items carry the labels of their specification, confirmed by running each routine (in both arms) and counting its fits. Real items are labelled by two independent labellers (Claude Opus agents), and disagreements are settled by the lead and, for the hardest cases, by the author.
- Labels are fixed before the reader sees any item (`gold/key.csv`, with the date).
- Blinding: items have random IDs and are packed like survey units. No file name or text says that an item belongs to a gold set.
- Split: a dev set (10 routines in both arms and 7 real items) to choose the prompt wording and the effort setting, and a test set (all other items) that is read once with the final settings. Both arms of a routine are in the same split. All real reuse positives are in the test set.
- Metrics on the test set, for each question and each arm: agreement with the labels; and for Q4 the pipeline recall, the share of reuse items that reach the lead check (section 6, step 5). The main recall is that of the `replace_cv_host` arm plus the real items.
- If the pipeline recall for Q4 on the test set is below 0.8, the reader changes to Claude Sonnet 5.5, and the test set is read once more. Both results are reported.

## 8. Estimation and reporting

- Simple counts of each rubric item in the sample taken.

## 9. Outputs

All in this folder:

- `protocol.md`, `rubric.md`: this protocol and the rubric, with their changes.
- `frame/`: the frame file, its source, and summary counts.
- `gold/`: the gold set, its key, and the reader results on it.
- `search_log.csv`: one row per frame repository taken in the random order, scope decision and reason.
- `reads/`: the raw reader answers (read A, read B, adjudicator, lead).
- `coded_units.csv`: one row per in-scope unit, URL, SHA, the final answers to Q1 to Q5, the summary class, the evidence permalinks and who decided.
- `report.md`: the estimates, the gold results and the limitations.

## 10. Known limitations

- The frame covers papers linked to code by Papers with Code up to July 2025. Code with no paper, and later papers, are outside it.
- The reader reads code and does not run it. Classes that depend on run-time behaviour (for example the default holdout of `HistGradientBoosting*`, which depends on the number of rows) follow the code as written.
- The two reads use the same model, so their errors are correlated. The gold set measures the combined recall; it does not remove the correlation.
- A unit counts once whatever its size or use.

## Deviations

2026-11-23, when the reader was written (before any reader run; details in `reader/README.md`):

- Packing (section 4): each line of a script starts with its line number and a tab. Reason: the rubric asks for evidence as `path:Lstart-Lend`, and a reader cannot count lines in a long file.
- Reader prompt (section 6, step 1): the system prompt has one sentence that gives the task before the text of `rubric.md`, and the user message ends with a short instruction after the packed unit. Reason: the rubric alone does not say where the unit is or which questions the reader answers.
- Read B of a gold item (section 6, step 2): the file order is seeded by the blind ID, because gold items have no single commit SHA.
- Effort (section 6, step 2): the rule that chooses the effort level on the dev set is in `reader/README.md`. It was fixed before the dev run.
