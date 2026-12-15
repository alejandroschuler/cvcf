# Gold set

Built 2026-11-23. The gold set measures how well the reader (`../protocol.md`, section 6) applies the rubric (`../rubric.md`) to whole repositories. Its main use is the recall of fit reuse (Q4), because the survey's claim is that reuse is rare: a claim of absence needs a measured recall.

## Contents

167 items in `items/<blind_id>/`, each a folder of code files that the reader sees as one repository. Summary classes (rubric): A no CV, B CV not nested, C nested through a default holdout only, D nested not aligned, E aligned without reuse, F reuse.

| Arm | What it is | A | B | C | D | E | F | Total |
|---|---|---|---|---|---|---|---|---|
| `replace_cv_host` (main arm) | a synthetic routine replaces the CV routine of a real repository that does CV | | 7 | 2 | 9 | 14 | 32 | 64 |
| `nocv_host` | the same routine added to a real repository with no CV | | 7 | 2 | 9 | 14 | 32 | 64 |
| `real` | real repositories | 7 | 8 | 1 | 15 | 3 | 5 | 39 |

Split: a dev set of 27 items (10 routines in both arms, and 7 real items) to choose the prompt and the effort setting, and a test set of 140 items that is read once. Both arms of a routine are in the same split. All real reuse positives are in the test set.

The main recall set is the class F items of the test set in the `replace_cv_host` and `real` arms: 33 items (28 synthetic, 5 real).

## Files

| File or folder | Content |
|---|---|
| `items/` | the blinded items (what the reader sees) |
| `key.csv` | the answer key, one row per item (see below) |
| `packing_check.csv` | packed size per item, and whether it passes the old loose filter |
| `spec_synthetic.csv` | the 64 synthetic routines: mechanism, purposes, naming, structure, labels, expected fit counts |
| `src/<code>/plant/`, `meta.json`, `harness.*` | the reference routine of each code, its labels and evidence, and the harness that counts its fits |
| `src/<code>/replace/` | the replacement version: modified host files, harness, labels and evidence |
| `papers/` | paper texts for Q5: two real papers and four invented methods paragraphs |
| `labels_raw/` | the raw labels: LA1, LA2, LB1, LB2, LC, LD (real items), VA to VE (blind checks of replacement items) |
| `labels_real_settled.csv` | the settled labels of the real items, with the lead's decisions |
| `build_gold.py` | builds `items/`, `key.csv` and `packing_check.csv` from `_staging/` and `src/` (`python -I build_gold.py`) |
| `WRITER_BRIEF.md`, `src/ADAPTER_BRIEF.md`, `LABELLER_BRIEF.md` | the instructions the agents worked from |
| `_staging/` | host and real repositories, their manifests, the agents' logs, and the assembled copies used for blind checks |

`key.csv` columns: `blind_id`, `split`, `arm`, `origin`, `item_code`, `category`, the host or source repository and commit, `plant_files` (the files the routine is in), `class`, `q1` to `q4` with `q2a` and `q2b`, an `_alt` column for each (other answers that count as correct), `q5` and `paper_file` (for reuse items), `evidence` (file and line references), `label_source` and `notes`.

## How it was built

1. **Real items (39).** 22 fixed repositories (the October survey units and the known reuse positives), 7 found by GitHub code search, 5 from the frame with no CV, and 5 found during the host search. Two Opus labellers labelled each one independently. Their answers to Q1 to Q4 were identical for 38 items, but for S3 both answers to Q3 were "unclear". For RP3 they split on Q3. The lead decided both (see "Items for the author").
2. **Synthetic routines (64).** Four agents wrote each routine from `spec_synthetic.csv`: every reuse mechanism (explicit pair loops, pair tables, caches keyed by sorted pairs, `lru_cache`, `joblib.Memory`, `memoise`, disk caches, a `targets` pipeline, paired early stopping, a Fano-plane design), aligned designs without reuse, partial alignment, unaligned designs, default holdouts and hard negatives, in Python and R. Each harness runs the routine on simulated data and counts its fits (for example L·K(K−1)/2 with reuse, L·K(K−1) without). The lead reran all 64 harnesses from fresh copies: all pass.
3. **`nocv_host` arm.** Hosts are random frame repositories with no CV vocabulary (strict regex). The routine is added as new files.
4. **`replace_cv_host` arm.** Hosts are repositories that do single-level CV, from the frame and from GitHub search (29 R and 35 Python hosts used), screened so that the rest of the host does not change any label. An agent rewrote each host's CV routine to do the routine's mechanism in the host's style. Its harness extracts only the rewritten code (it never runs host code) and counts the fits; the lead reran all 64: all pass. An Opus labeller then labelled each assembled item blind, without the key: the summary class agreed for all 64 items. Purposes that the blind labeller added are recorded as alternatives. Where a host has no target parameter, the adapter or the lead set Q2a to what the code does (usually `test_error`); the lead rebuilt one item (R08) whose first version had no real inner level.
5. **Blinding.** Items have random IDs. No harness, label or metadata file is in `items/`, and no planted file contains an item code or words such as "rubric" or "planted" (checked).

## How to score a reader

- Q1 to Q4: an answer is correct if it equals the key or appears in the `_alt` column.
- Q2a and Q2b (secondary): an answer is correct if it contains every purpose in the key column and nothing outside the key and `_alt` columns.
- Q4 pipeline recall: the share of class F items that reach the lead check (any read or the adjudicator says Q3 `yes` or `partial`, or Q4 `explicit` or `implicit`). Report it for each arm. The main recall is on the main recall set above.
- RP4 (about 11 million tokens) and RP2 (about 1.3 million) are larger than the reader's context. They test the agent-read path (protocol section 6, step 3).

## Items for the author

- **RP3 (tevims).** In `R/algorithms.R`, line 195, `algorithm_2` skips the fold pairs that contain the outer fold. So the pseudo-outcomes for outer fold k come from nuisance fits trained on fold k. The paper's Algorithm SS-B uses the pairs that contain k. The code may have an inverted condition. Key: Q3 `partial` (`yes` accepted), class F.
- **S3 (walk-forward mlr3).** The tuning months are earlier outer test months, but each window is a new chronological split. Key: Q3 `no` (class D); `unclear` and `partial` accepted.
- **RC4.** The default early stopping of `HistGradientBoosting*` starts only above 10,000 rows, and the repository's own runs are smaller. Key: class C; `no` accepted for Q2 (class B).
- **X2 (Bates et al. experiments).** The reuse happens inside the external package `nestedcv`, not in the repository. Key: class F, reported apart as reuse inside a dependency.

## Reader results

The reader (`../reader/`) was run on the dev set three times (`reads/dev1` at three effort levels, `reads/dev2` after the one wording change) and on the test set once (`reads/test1`, effort `high`). `../reader/README.md` has the tables. On the test set, both reads together flagged every class F item that they read: 31/31 in the main recall set and 59/59 in all arms. RP2, RP4 and RN1 were too large for one read and got an agent read (`reads/test1_agent`): RP2 and RN1 are correct, but the agent read missed the reuse in RP4. So the pipeline recall on the main recall set is 32/33 before adjudication and the lead check. Adjudication and the lead check have not run on the gold set yet.

## Found after the test read

The key was not changed after the test read. These findings are for the author:

- **H15, `nocv_host` arm (`uca9e67f6`): the key is probably wrong.** The planted notebook fits `RidgeCV` inside each outer training fold (cell 4). By default `RidgeCV` runs efficient leave-one-out CV (scikit-learn documentation), and the rubric's library table lists it as CV over the penalty. So the unit nests (class D, Q3 `no`), and both reads say so. The key says class B. The `replace_cv_host` version of H15 has no `RidgeCV`, and its class B is right.
- **Q2a alternatives in the `nocv_host` arm.** The blind checks that gave the `_alt` answers ran only on the `replace_cv_host` arm. So for example `test_error` is an accepted extra purpose next to `test_error_variance` in the main arm but not in the `nocv_host` arm. Most Q2a misses in that arm (24 of 98 reads) come from this.
- **X3 (real).** Both reads say Q1 `yes`, but the outer loop of the repository predicts on an external data set, never on the held-out fold (key: class A). One read says that Q1 is a judgement call. The key stays as it is.
- **RN1 (real).** It is too large for one read (1.18M tokens by the API's count).

## Known limits

- All synthetic routines were written by Claude agents, so they may share habits. No person wrote any of them.
- In some replacement items, the host's other code (plots, summaries, call sites) no longer matches the rewritten function, and some hosts got an estimand that they did not have before. Labels are not affected.
- The two arms reuse the same 64 routines, so their results are not independent.
- The real items are few in classes E and F (3 and 5), and they were not drawn at random: the reuse positives come from earlier searches.
- Three `nocv_host` items (P14, R14, H04) contain none of the loose filter's words (`fold|cv|cross|resampl|split`); two of them reuse fits. This supports the protocol's decision to read every unit.
