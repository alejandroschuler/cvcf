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

## Commands

From `nested-cv-survey/`:

```bash
uv run --with anthropic python -I reader/read.py build --split dev --efforts low,medium,high --out gold/reads/dev1
uv run --with anthropic python -I reader/read.py run --out gold/reads/dev1
python3 -I reader/score.py --out gold/reads/dev1
```

The API key comes from `ANTHROPIC_API_KEY` in the environment.
