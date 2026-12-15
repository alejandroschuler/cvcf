# Protocol: nested cross-validation and fit reuse in public research code

Final protocol of the survey run, 2026-11-23. The reader and the triage that it uses were validated on the gold set before the run (section 7).

## 1. Question and estimands

The paper claims that aligned nested cross-validation with fit reuse is rare. The survey measures, in public research code linked to statistics, economics and quantitative biology papers, how often code that nests CV aligns its inner folds with its outer folds, and how often it reuses inner fits across outer folds.

The population is the in-scope units (section 3) whose code shows evidence of CV (the triage, section 5). The rubric (`rubric.md`) gives each unit one summary class:

| Class | Meaning |
|---|---|
| A | No CV |
| B | CV, not nested |
| C | Nested only through a default holdout of a learner |
| D | Nested, not aligned |
| E | Aligned or partially aligned, no reuse |
| F | Reuse of inner fits across outer folds |

Estimands, over the units read:

- Primary: the share of class F among units with their own inner level, F / (D + E + F).
- Secondary: the share of classes E and F on the same denominator.
- Also: the count of each class, F / (C + D + E + F), the purposes (Q2a, Q2b) of nested units, and Q5 for each class F unit.

## 2. Rubric

`rubric.md`, with its SHA-256 checksum recorded in the manifest of each run. The reads and the adjudicator answer Q1 to Q4. The lead check answers Q5.

## 3. Frame and units

- **Frame:** the Papers with Code archive of links between papers and code, Hugging Face dataset `pwc-archive/links-between-paper-and-code` (300,161 rows, checked 2026-11-23). `frame/pwc_links.parquet` is the copy used, and `frame/frame_source.json` gives its source and checksum. The frame covers papers linked to code up to July 2025.
- **Unit:** one GitHub repository, at the head of its default branch on the day it is fetched (the commit SHA is recorded). Its identifier is `owner/name` in lower case, from the frame's `repo_url` without a trailing `.git`. The unit's papers are all the frame's papers linked to it. Two identifiers that GitHub resolves to the same repository are one unit, and the first one in the order of section 5 is kept.
- **In scope:** a unit is in scope if all of these are true:
  1. at least one of its papers has an arXiv primary category in `stat.*`, `econ.*` or `q-bio.*`;
  2. the repository exists, is public and is not a fork;
  3. GitHub gives its primary language as Python, R or Jupyter Notebook;
  4. at least one of its files passes the file filter (section 4).

  Units that are not in scope get a reason code: `E-category`, `E-missing`, `E-duplicate`, `E-fork`, `E-lang`, `E-fetch` (the repository exists but cannot be fetched), `E-nofiles`.

## 4. Retrieval and packing

- **Categories:** the arXiv metadata snapshot, read from its Hugging Face mirror `librarian-bots/arxiv-metadata-snapshot` at one fixed commit (`survey/arxiv_categories.py`). The primary category is the first category listed. `frame/arxiv_categories.parquet` holds the identifiers and categories, and `frame/arxiv_categories_source.json` gives the commit. An identifier that is not in the snapshot has no category.
- **Repository data:** the GitHub REST API (`repos/{owner}/{name}`).
- **Fetch:** a shallow (depth 1) partial clone of the default branch without file contents, then a sparse checkout of the kept file types only. The commit SHA is recorded. Downloaded code is never run.
- **File filter:** keep files with extension `.py`, `.ipynb`, `.R`, `.r`, `.Rmd`, `.rmd`, `.qmd`. Drop any path with a component in `.git`, `venv`, `.venv`, `env`, `.env`, `site-packages`, `node_modules`, `third_party`, `third-party`, `vendor`, `external`, `build`, `dist`, `__pycache__`, `.ipynb_checkpoints`, `renv`, `packrat`, `.tox`, `.eggs`. Drop files larger than 1,000,000 bytes and symbolic links.
- **Packing:** one text, files in path order, each after a line `=== <path> ===`. Each line of a script starts with its line number and a tab. Notebooks show only the source of their code cells, each after a line `# cell N`.
- **Store:** the kept files of each unit and its SHA are kept in `store/` (not in git).

## 5. Triage and sample

1. **Order:** the unique unit identifiers of the frame, sorted, then shuffled with `random.Random(20261126)`. Units are taken in this order, and the scope of each is checked (section 3). Each unit taken goes into `search_log.csv` with its decision and reason code.
2. **Triage:** each in-scope unit gets one triage read by Claude Haiku 5.5 (`claude-haiku-5-5`) through the Message Batches API, as `reader/triage.py` does it: effort `high`, structured output, code only. The triage sees all the packed code if it is at most 100,000 characters, and otherwise a structural summary of at most 60,000 characters (an outline of the function definitions, then the best window of each file, then more windows by score; a window qualifies by CV words or by the shape of a CV loop). It answers whether the code shows evidence of held-out evaluation (`yes` or `no`) and the kinds of evidence.
3. **Exclusion:** a unit is excluded with code `E-triage` if the triage answers `no`, or if its only kinds of evidence are `holdout_split` and `early_stopping`.
4. **Sample:** the first 1,000 units in the order that are in scope and pass the triage, or all of them if there are fewer.

## 6. Reading, adjudication and lead check

1. **Reader:** Claude Haiku 5.5 through the Message Batches API, as `reader/read.py` does it: effort `high`, adaptive thinking, `max_tokens` 64,000, the rubric as the system prompt, the packed unit and the fixed instruction as the user message, and structured output with the rubric's JSON format. The manifest of each run records the commit of `reader/read.py`.
2. **Two reads per unit:** read A gets the files in path order, read B in a random order seeded by the unit's SHA.
3. **Failed requests:** requests that fail on the server side or expire are sent again, at most three times in all.
4. **Oversize units:** a unit is not read if its packed text is larger than about 900,000 tokens (estimated as characters / 2) or if the API rejects its request as too long. These units go into `oversize.csv` with their size. How they are read is decided after the reads of the other units, before any of them is read, and they are reported apart.
5. **Adjudication:** Claude Sonnet 5.5 (`claude-sonnet-5-5`), through the Message Batches API, adjudicates a unit when either read answers `unclear` to Q1 to Q4, a read has no valid answer, or the two reads give different summary classes. It gets the rubric, the packed unit and both answers, and it gives an answer in the same JSON format. Its answer replaces the two reads.
6. **Lead check:** every unit where a read or the adjudicator answers Q3 `yes` or `partial`, or Q4 `explicit` or `implicit`, is checked by Claude Opus 5.5 (`claude-opus-5-5`) through the Message Batches API. It gets the rubric, the packed unit and all earlier answers with their evidence, and it gives the final answer to Q1 to Q4 in the same JSON format. Before the survey's lead check, the same check runs on the gold test items that the test reads flagged, and its agreement with the key is reported.
7. **Class F units and Q5:** for each unit whose final class is F, the lead (Claude Opus in a Claude Code session, with file tools) reads the cited code to confirm the reuse. The lead then reads the unit's papers (with appendix and supplement) and answers Q5 with a quote and its location.

## 7. Validation of the reader and the triage

The gold set (`gold/`, described in `gold/README.md`) has 167 items: real repositories, and synthetic routines (in two arms: replacing the CV routine of a real repository, or added to a repository with no CV). For the reader, the effort level and the wording were chosen on the dev set by a rule fixed in advance, and the test set was read once with the final configuration. The triage was run on all gold items, with their normal input and with a forced summary. `reader/README.md` has the results. The survey uses exactly these configurations. The main measures are the share of class F test items that both reads together flag for the lead check, and the share of nested gold items that the triage keeps.

## 8. Reporting

`report.md` gives:

- the number of units taken, in scope, kept by the triage and read, the exclusions by reason code, and the oversize units with how they were read;
- the count of each class and of each answer, and the estimands of section 1 with exact (Clopper-Pearson) 95% intervals;
- each class F unit with its evidence and its Q5 answer;
- the gold results of the reader, the triage and the lead check;
- the cost of each step.

## 9. Outputs

All in this folder:

| File or folder | Content |
|---|---|
| `protocol.md`, `rubric.md` | this protocol and the rubric |
| `frame/` | the frame file, its source and summary counts |
| `gold/`, `reader/` | the gold set, the reader and the triage, and their results on the gold set |
| `survey/` | the scripts of retrieval and sample selection |
| `search_log.csv` | one row per unit taken: papers and categories, GitHub data, SHA, scope decision and reason code, triage answer, and whether the unit is in the sample |
| `oversize.csv` | the units too large for one read, with their size |
| `reads/` | the raw answers of the triage, the reads, the adjudicator and the lead check, with each run's manifest |
| `coded_units.csv` | one row per unit read: identifier, SHA, final answers to Q1 to Q5, class, evidence and the step that decided it |
| `report.md` | the estimates, the gold results and the limits |

## 10. Known limits

- The frame has only code that Papers with Code linked to a paper up to July 2025, and only papers with an arXiv primary category in statistics, economics or quantitative biology. Code with no paper, later papers and other fields are outside it.
- The triage excludes units without a trace. Its recall was measured on the gold set, whose CV routines are easier to see than some real ones. A unit whose CV the triage misses is not in the population, so the estimates apply to units with visible evidence of CV.
- The reader reads code and does not run it. Classes that depend on run-time behaviour (for example the default holdout of `HistGradientBoosting*`, which depends on the number of rows) follow the code as written.
- The two reads use the same model, so their errors are correlated. The gold set measures the recall of both reads together.
- The gold set's synthetic routines were written by Claude agents, and it has few real reuse units, so the measured recall applies most directly to code like the gold items.
- A unit counts once, whatever its size or use.
