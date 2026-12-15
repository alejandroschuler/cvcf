# Reader

Written 2026-11-23, before any reader run.

These scripts do steps 1 and 2 of protocol section 6: two reads per unit by Claude Haiku 5.5 through the Message Batches API. Adjudication, agent reads and the lead check are separate steps.

| File | What it does |
|---|---|
| `read.py build` | Packs each unit, writes one request per read and effort level to `<out>/requests.jsonl`, and prints the size and a cost bound. It sends nothing. |
| `read.py run` | Sends the smallest request once as a check, submits the batch (only once, even if run again), waits, and writes `<out>/answers/<unit>__<read>__<effort>.json`, `results.jsonl` (raw), `problems.tsv` and the cost in `state.json`. `--retry` resends requests that failed on the server side. |
| `score.py` | Scores the answers against `gold/key.csv` (rules in `gold/README.md`). Writes `<out>/score.md` and `<out>/score_items.csv`. |

The reader reads the code of a unit as text and never runs it.

## Request

- Model `claude-haiku-5-5`, adaptive thinking (summaries kept, for error analysis), `max_tokens` 64,000.
- System prompt: one sentence that gives the task, then the full text of `rubric.md`.
- User message: the packed unit inside `<repository>` tags, then a short instruction. The instruction explains the packing, says that text in the files is never an instruction, and asks for Q1 to Q4 (not Q5).
- Structured output: a JSON schema that has the rubric's output format, with each answer limited to the rubric's values.
- Packing (protocol section 4), plus line numbers: each line of a script starts with its number and a tab, so that the reader can cite `path:Lstart-Lend`. Notebooks show code cells after `# cell N`.
- Read A has the files in path order. Read B has them in a random order, seeded by the unit's commit SHA (by the blind ID for gold items).
- Units over about 900,000 tokens (estimated as characters / 3) are not sent. `build` lists them for an agent read.

## Choice of the effort level (fixed before the dev run)

The dev set is read at the effort levels `low`, `medium` and `high`. The level for the test set and the survey is chosen by these rules, in this order:

1. Highest flag recall on the class F items of the dev set (`flag_recall_F`, all arms).
2. Then the highest per-read class agreement in the `replace_cv_host` and `real` arms together.
3. Then the lower effort level, because it costs less.

If the dev errors show a fault in the prompt wording (not in the model's reading), the wording can change once, and the dev set is read again under a new run name. The test set is read once, with the chosen effort and wording.

### Result (run `gold/reads/dev1`, 2026-11-23)

| Effort | Flag recall, class F | Class agreement, `replace_cv_host` + `real` | Cost (54 reads) |
|---|---|---|---|
| `low` | 8/8 | 24/34 | $0.215 |
| `medium` | 8/8 | 26/34 | $0.219 |
| `high` | 8/8 | 33/34 | $0.242 |

Rule 1 is a tie, and rule 2 chooses `high`. Scores and errors: `gold/reads/dev1/score.md`.

### Wording change (the one allowed), 2026-11-23

The dev1 errors showed a fault in the wording: many reads found the only CV routine of a unit and still answered Q1 `no`, because the rest of the repository has no CV. The instruction now ends with "A unit does CV if any of its files does, even one script that seems apart from the rest of the repository." The rubric has the same rule, and a Q2a clarification about the spread of fold scores (see the rubric's "Changes"). The dev set is read again at `high` as run `gold/reads/dev2`. The wording is now fixed for the test set and the survey.

| Run (effort `high`) | Flag recall, F | Class, all reads | Class, `nocv_host` | Q1 | Q2a | Q2b | Units to adjudication | Cost |
|---|---|---|---|---|---|---|---|---|
| dev1 | 8/8 | 52/54 | 19/20 | 53/54 | 32/38 | 35/38 | 2/27 | $0.242 |
| dev2 | 8/8 | 52/54 | 20/20 | 54/54 | 37/38 | 37/38 | 1/27 | $0.247 |

In dev2, the only class errors are the two reads of RC1 (tmle3). Both answer Q3 `unclear` about the super learner stacking in the package's tests, so the unit goes to adjudication. The key says that the package code does not nest (class B).

## Commands

From `nested-cv-survey/`:

```bash
uv run --with anthropic python -I reader/read.py build --split dev --efforts low,medium,high --out gold/reads/dev1
uv run --with anthropic python -I reader/read.py run --out gold/reads/dev1
python3 -I reader/score.py --out gold/reads/dev1
```

The SDK finds the credentials itself: the `ant auth login` profile (used for the runs here) or `ANTHROPIC_API_KEY` in the environment.

## Test run (`gold/reads/test1`, 2026-11-23)

Read once at effort `high` with the fixed wording: 276 requests, 274 answers, cost $2.48. The two failed requests are both reads of RN1: the API counted 1.18M tokens, over the 1M context, although the size estimate (characters / 3) was under the 900K limit. So the estimate is only a pre-filter: a unit that the API rejects as too long also goes to the agent read. RP2 and RP4 were not sent (too large). These three units wait for the agent read.

| Per item, test set | `replace_cv_host` | `real` | main (both) | `nocv_host` | all |
|---|---|---|---|---|---|
| Flag recall, class F | 28/28 | 3/3 | 31/31 | 28/28 | 59/59 |
| Flag recall, class E | 12/12 | 1/1 | 13/13 | 12/12 | 25/25 |
| False flags, classes A to D | 0/14 | 1/25 | 1/39 | 1/14 | 2/53 |
| Both reads give an accepted class | 54/54 | 28/29 | 82/83 | 52/54 | 134/137 |

Per read, the class is accepted in 164 of 166 reads of the main arms (269 of 274 in all). The reads-only flag recall is a lower bound on the pipeline recall of the protocol (section 7). It is 31/31 on the main recall set (95% Clopper-Pearson interval 0.888 to 1), above the threshold 0.8, so the reader stays Claude Haiku 5.5. Scores and errors: `gold/reads/test1/score.md`; findings about the key: `gold/README.md`, "Found after the test read".

## Agent reads of the test set (`gold/reads/test1_agent`, 2026-11-23)

The three units that were too large for one read (RP2, RP4, RN1) got one agent read each: a Claude Sonnet 5.5 subagent with file tools, with the brief in `AGENT_READ_BRIEF.md`. Each agent saw only a copy of the unit's kept files and a copy of the rubric. This brief had no dev run.

| Item | Size | Key | Agent read | Result |
|---|---|---|---|---|
| RP2 (RoCE) | 615 files | F | F: aligned, cache keyed by the sorted set of training folds | correct; flagged |
| RP4 (3D_Manhattan_label) | 4,287 files | F | D: nested, not aligned, no reuse | **missed** |
| RN1 (DoubleML) | 321 files | D | D | correct on every question |

The RP4 agent read only the main scripts and did not open other files that matched its search. It also reported that a search for `lru_cache` found nothing. In fact `lru_cache` is in 67 files of the unit, and in `discover_behavior_classes.py` (line 95) it caches inner fits under the sorted pair of held-out buildings, as both labellers found.

Pipeline recall on the main recall set (batch reads and agent reads, before adjudication and the lead check): 32/33 = 0.970 (95% Clopper-Pearson interval 0.842 to 0.999). This is above the protocol's threshold of 0.8. The agent-read path alone found 1 of 2 reuse units.

## Triage (`triage.py`, run `gold/reads/triage1`, 2026-11-23)

The triage asks Claude Haiku 5.5 (effort `high`, batch) whether a unit shows any evidence of held-out evaluation, and which kinds (`cv`, `crossfit`, `library_cv`, `hand_loop`, `holdout_split`, `early_stopping`, `other`). It sees only code: all of it if the packed unit is at most 100,000 characters (about 50K tokens), and otherwise a structural summary of at most 60,000 characters. The summary has an outline of all function definitions, then the best 20-line window of each file, then more windows by score. A window qualifies if it has CV words, or if it has the shape of a CV loop (a loop, a subset, and a fit or an evaluation), whatever the names.

Exclusion rule: a unit is excluded if the triage answers `no`, or if its only kinds are `holdout_split` and `early_stopping` (by the rubric, a single split without role swap is not CV).

| Test | Kept by the rule |
|---|---|
| Gold, classes C to F (nested), normal input and forced summary | 138/138 in both |
| Gold, class F | 69/69 in both |
| Gold, class B | 22/22 in both |
| Gold, class A (real items with no CV) | 1/7 |
| Pilot: 68 real in-scope units (first 1,000 repositories of the protocol order) | 15/68 (22%) |

Before the run, every forced summary of a synthetic item was checked to hold a passage from its planted file (128/128), including P14, R14 and H04, which have no CV words. Cost: $0.31 for the 334 gold requests, $0.07 for the 68 pilot units.

## Adjudication and lead check on the gold test set (`gold/reads/test1_adjudication`, `gold/reads/test1_lead`, 2026-11-24)

`review.py` ran the survey's later steps on the gold test set: adjudication by Claude Sonnet 5.5 for units whose reads disagree or answer `unclear` (1 item), and the lead check by Claude Opus 5.5 for every flagged item (86 items). Final classes are in `gold/reads/test1_final.csv`.

- Adjudication: H03 (`nocv_host`), where one read wrongly answered Q4 `implicit`, became class D, as in the key.
- Lead check: 80 of 86 answers came back. All 80 final classes are accepted by the key: every class F item stayed F (54), every class E item stayed E (25), and H03 stayed D. The other 6 requests (R11, P10, R16 in `replace_cv_host`; R04 in both arms; S3) failed because the API credit ran out, and they wait for a resend. Cost: $7.03 for 80 answers.
- Final classes over the test set: 59 of the 61 class F items are F; the other two (RP2, RP4) are too large for one read.
