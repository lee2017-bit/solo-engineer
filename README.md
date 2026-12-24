# solo-engineer

A single-agent harness for [Physical-Engineering's Last Exam](https://www.kaggle.com/competitions/physical-engineerings-last-exam).
One model reads the project folder, writes a checklist with the limit and source of each constraint, does the work in
code, and reviews it once as an opponent. Where the sources allow two readings of a sign, a direction or a governing
value, it computes both and reports both.

It is built on the organisers' reference harness, `sample_submissions/custom-openai` of the PLEBench kit (Copyright 2026
Google LLC, Apache-2.0). `taskbridge.py` is unchanged.

| File | Purpose |
|---|---|
| `harness.py` | The agent: instructions, tools, compaction, retries and limits |
| `serve.py` | Entry point |
| `taskbridge.py` | Serve protocol, from the kit |
| `submission.yaml` | Model, build and start commands |
| `artifacts/` | Results on the public dev tasks |

## What we changed

- **Instructions and review.** A checklist with sources, the two-readings rule, and one adversarial review before the
  answer is accepted.
- **Drawings.** `view_file` shows an image or a page of a PDF or office file, and can zoom into a region.
- **Long tasks.** Near 120,000 prompt tokens the model writes notes that mark each value as read, computed or assumed,
  and continues in a fresh conversation. Earlier turns are never edited.
- **Limits.** It finishes at 95M tokens, before the 100M limit, and before the time limit.
- **Failures.** Rate limits and outages are retried until the deadline. An empty turn is asked again with a larger output
  limit and is not taken as a finished task.

## Dev artifacts

| Task | Model | Code | Local score |
|---|---|---|---|
| `engineers-estimate-check` | `claude-opus-5-5` | as submitted | 0.565 |
| `heat-rejection-life-cycle-cost` | `claude-opus-5-5` | as submitted | 0.386 |
| `mv-conveyance-study` | `claude-opus-5-5` | as submitted | 0.000 |
| `roof-deck-design` | `gpt-6-luna` | earlier (v5) | 0.267 |
| `data-hall-device-takeoff` | `gpt-6-luna` | earlier (v1) | 0.209 |
| `wind-diaphragm-shear` | `gpt-6-luna` | earlier (v5) | 0.205 |
| `data-hall-mep-routing` | `gpt-6-luna` | earlier (v1) | 0.000 |

"As submitted" means the same `harness.py`, `serve.py` and `taskbridge.py`; only the settings differ: `high` effort and a
local spending limit of $7 per task ($3.92 for `mv-conveyance-study`). The limit ended the heat rejection and conveyance
runs early, and the conveyance package holds only its templates. The earlier versions had no two-readings rule, 95M stop
or empty-turn handling, and stopped after a few minutes of failed calls.

The local judge was `claude-opus-5-5`. Trajectories are left out because they quote the task documents. The other 22 dev
tasks have no artifacts: some need more memory and disk than our machine has, and the rest were not run with this harness.

## Run it

```bash
uv run python -m kit check ../solo-engineer
uv run python eval/run.py ../solo-engineer --tasks roof-deck-design
```

## License

Apache-2.0, see `LICENSE`.
