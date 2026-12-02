# SAWM & Basira Liquid Memory on MEME

**0.37** overall on [MEME](https://github.com/wagmi97/MEME) (Multi-entity & Evolving Memory Evaluation, [arXiv 2605.12477](https://arxiv.org/abs/2605.12477)):
100 episodes, one run, through the production Basira API. **This is not the best score in the paper**: MD-flat reaches 0.42 and the
in-context baseline 0.41 (both with the same answering model). Every answer, every judge verdict and the adapter are published here.

## Follow-up pilot (8 episodes)

In a paired pilot run on 2 December 2026, write-time cascade reached **0.519** on the same eight personal-life episodes that scored **0.396** with deep recall and **0.458** with the earlier declared-facts SDK. All three used `gpt-4.1-mini` as the reader and `gpt-4o` as the judge, with the MEME prompts and scoring rules used in this repository. The development episodes were `pl_001` through `pl_004` and `pl_007` through `pl_010`.

![MEME pilot overall scores. Development 39.6%, 45.8%, and 51.9%. Held-out validation 37.5% and 41.5%.](assets/meme-pilot-results.png)

| Task | Deep recall | Earlier declared-facts SDK | Write-time cascade |
|---|---:|---:|---:|
| Exact recall | 8/8 | 8/8 | 8/8 |
| Aggregation | 5/8 | 6/8 | 5/8 |
| Tracking | 6/8 | 5/8 | 5/8 |
| Deletion | 0/8 | 3/8 | 3/8 |
| **Cascade** | **0/11** | **0/11** | **4/11** |
| **Absence** | **0/8** | **0/8** | **1/8** |
| **Mean of six tasks** | **0.396** | **0.458** | **0.519** |

On eight held-out episodes (`pl_011` through `pl_018`), write-time cascade scored **0.415** versus **0.375** for deep recall. Cascade improved from **0/11 to 4/11**, and Absence stayed at **0/9**. This configuration has been evaluated on the two eight-episode cohorts above. The published 100-episode score remains **0.37**. An Opus reader would be a separate benchmark configuration.

![MEME pilot scores by task. In development, Cascade rises from 0/11 to 4/11 and Absence from 0/8 to 1/8. In validation, Cascade reaches 4/11 and Absence stays at 0/9.](assets/meme-pilot-by-task.png)

## In short: the memory recalled the facts, the answering model got them wrong

On the two dependency tasks, **Cascade and Absence, Basira's recall returned every fact needed to answer in all 259 of the 259 questions that were answered
wrongly.** The wrong answers came from the answering model, `gpt-4.1-mini` (a 2025 model, imposed by the test for every system), which did not connect the
recalled facts: it did not apply the dependency rule after a change, and it did not say "I don't know" when something no longer existed. The test's own
authors show that this model scores only 0.70 overall even when it is handed nothing but the right facts, with no memory system at all.

To be exact about the rest, so that nothing here is overstated:

- **Deletion (0.16):** the model repeats a value the user asked to forget, but the fault is also ours: our adapter does not apply "forget this" requests, so the old
  value is still recalled alongside the request (details below).
- **Aggregation (0.29) and Tracking (0.75):** 39 of the 96 wrong answers come from items the recall did not return. Those are recall gaps on our side.
- **Exact recall: 1.00.** Basira found every exact value asked for.

![Overall scores from the original 100-episode run and paper baselines](assets/meme-results.png)

## Result

| Task | SAWM & Basira | MD-flat (paper, best) | In-context (paper) | Mem0 (paper) | BM25 (paper) |
|---|---:|---:|---:|---:|---:|
| Exact recall | **1.00** | 0.94 | 1.00 | 0.67 | 1.00 |
| Aggregation | 0.29 | 0.45 | 0.27 | 0.35 | 0.05 |
| Tracking | 0.75 | 0.77 | 0.69 | 0.43 | 0.16 |
| Deletion | 0.16 | 0.25 | 0.45 | 0.21 | 0.27 |
| Cascade | 0.04 | 0.05 | 0.03 | 0.03 | 0.02 |
| Absence | 0.01 | 0.06 | 0.03 | 0.00 | 0.00 |
| **Overall (mean of six)** | **0.37** | **0.42** | 0.41 | 0.28 | 0.25 |

![Per-task scores from the original 100-episode run and paper baselines](assets/meme-by-task.png)

The paper's figures are its Table 2, run by its own authors on their setup. Ours is a single self-run. **This is not a ranking.**

## What went wrong, and where

The answering model is fixed by the test (`gpt-4.1-mini`, one unified prompt). The paper shows it caps every system: given **only** the
right facts and no memory system at all, it scores 0.70 overall (0.47 on aggregation, 0.62 on deletion, 0.74 on Cascade, 0.37 on Absence;
Table 20 of the paper). For comparison, Claude Opus 4.7 reaches 0.91 in the same setting.

We checked, on all 100 episodes, what Basira recalled for each failed question (the judge's own classification plus a text check that the
expected values appear in the recalled context):

| Task | Questions | Failures | "Knew but failed" (judge) | Failures with every expected value in the recalled context |
|---|---:|---:|---:|---:|
| Cascade | 164 | 142 | 137 | 142 / 142 |
| Absence | 120 | 117 | 117 | 117 / 117 |
| Deletion | 100 | 83 | 79 | 83 / 83 |
| Aggregation | 100 | 71 | - | 47 / 71 |
| Tracking | 100 | 25 | - | 10 / 25 |

(Questions = real passes + "trivial" passes + failures. The test's own filter discards trivial passes: 16 on Cascade, 2 on Absence, 1 on Deletion.
The remaining failures not marked "knew but failed" are "never knew": 5 on Cascade and 4 on Deletion.)

What this shows, and what it does not:

- **Cascade and Absence (259 of 259 failures): the recalled memories contained the needed facts**, and `gpt-4.1-mini` did not connect them
  (the dependency rule, the change, the absence). This is the same failure the paper reports for every system.
- **Deletion is a different case, and the fault is in our setup, not only the model.** Our adapter writes a "forget this" request as an ordinary dated
  message and has no step that applies it. Recall then returns the old value *and* the request, and the model repeats the old value ("James", "eggs").
  The value being present in the context is exactly what the test penalizes. A deletion-aware adapter would be a different configuration.
- **Aggregation and Tracking (39 failures): the recall missed some of the items.** These are real recall gaps on our side, not model errors.
  The text check only tests that the expected strings appear in the context; it does not prove the model could have used them.

## Method

- **Adapter** ([`adapter/basira_memory.py`](adapter/basira_memory.py), registered with [`adapter/run_agent.py.patch`](adapter/run_agent.py.patch)): a new Basira entity per
  episode; each session written with `POST /events:batch`, every message dated with the session timestamp, waiting for the job to complete;
  one `POST /recall` per question with automatic depth; the recalled memories and their dates are returned as the context. MEME's own
  answering prompt and judge are used unchanged. The recalled cards carry the entity's name as a prefix (`<name> mentions <message>`), visible in the context.
- **Answering model** `gpt-4.1-mini` (temperature 0), **judge** `gpt-4o` (temperature 0): MEME's defaults. Dataset: `filler32k`, 100 episodes (50 personal life, 50 software project), 684 post-change questions.
- **One run.** Before it we ran a single pilot episode (`pl_001`) to check the pipeline; it is not part of the result. The full run took about 3 hours with 8 episodes in parallel; the judge took 42 seconds. 0 answers were errors.
- **Scoring.** MEME's repository has no aggregation script, so the table is our reconstruction ([`scripts/aggregate.py`](scripts/aggregate.py)): pass rate over post-change questions;
  Deletion, Cascade and Absence count only "real" passes (the test's trivial-pass filter); overall is the unweighted mean of the six. The paper's exact
  aggregation is unconfirmed. A variant that gives partial credit on aggregation and tracking would read higher (about 0.47); we use the stricter one and
  have not calibrated against the paper's own baselines.

## Limits

- Self-run by SAWM & Basira, not independently verified.
- The 100-episode result uses one run and one answering model. The follow-up above covers two small cohorts.
- Basira entities created for this run belong to a benchmark space and are not purged.

## Files

| Path | Content |
|---|---|
| `results.json` | per-task figures and failure analysis |
| `answers/answers-compact.jsonl` | 1,168 questions: gold, answer, verdict, judge reason |
| `answers/answers-and-verdicts.tar.gz` | full judge files per episode (answers, recalled context, verdicts) |
| `adapter/` | the adapter and the patch that registers it in MEME's runner |
| `scripts/aggregate.py` | recomputes the table from the judge files (no model call) |
| `charts/chart.py` | generator of the original 100-episode charts |
| `charts/follow_up.py` | generator of the follow-up pilot charts (Matplotlib) |

Re-check: `tar xzf answers/answers-and-verdicts.tar.gz` then `python3 scripts/aggregate.py memejudge`.
MEME code is MIT and its dataset CC BY 4.0; the dataset is not republished here. This repository: MIT.
