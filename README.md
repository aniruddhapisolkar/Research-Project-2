# Research-Project-2

This repository contains train and validation splits sampled from Hugging Face [`lm-provers/FineProofs-SFT`](https://huggingface.co/datasets/lm-provers/FineProofs-SFT).

## Splits

| Split | File | Problems | Categories |
| --- | --- | ---: | --- |
| Train | `data/data.parquet`, `data/data.jsonl` | 256 | 64 each of Algebra, Combinatorics, Geometry, Number Theory |
| Validation | `data/val.parquet`, `data/val.jsonl` | 64 | 16 each of Algebra, Combinatorics, Geometry, Number Theory |

Both splits were drawn with random seed `42`. Train and validation are disjoint, each split has unique problems, and neither split contains USAMO 2025 or USAMO 2026 problems.

## Schema

| Column | Type | Description |
| --- | --- | --- |
| `problem` | string | Problem statement |
| `reasoning_content` | string | Chain-of-thought reasoning trace |
| `proof` | string | Final proof / solution |
| `category` | string | Algebra, Combinatorics, Geometry, or Number Theory |
| `competition` | string | Source competition and year, when available |
| `gemini-3-pro-grade` | int | Gemini-3-Pro grade on the IMO-ProofBench 0–7 scale |
| `qwen3-4b-thinking-reward@128` | float | Mean reward / difficulty score from Qwen3-4B-Thinking |
| `source` | string | `olympiads` or `aops` |
| `messages` | list | Chat-format conversation with `<think>` tags |

FineProofs-SFT includes score columns, and the source dataset card states that incorrect or low-scoring proofs were not filtered out. This repository does filter them.

## Verification

Every candidate row was checked for:

- a uniquely closed `<think>` reasoning block and a non-empty final proof after `</think>`
- an explicit proof of at least 400 characters, rather than a boxed answer, JSON blob, or bare numeric answer
- no obvious truncation or unbalanced LaTeX display math
- no degenerate repetition loops in the published proof
- no unresolved image or diagram references
- no failure admissions or unfinished meta / self-score commentary in the final proof
- `gemini-3-pro-grade` of at least 4 (Incorrect = 0 and Partial = 1–3 were treated as incorrect or low-scoring)

The Qwen reward column is a difficulty / student-success signal, not a proof-correctness label, so it was not used as a filter.

Rows that failed were replaced deterministically with a later unused problem from the same category that passed the same checks.

- Train: 66 of the original 256 problems were replaced; 190 were kept
- Validation: 14 of the initial 64 sampled problems were replaced

After replacement, train grades are 253×7, 2×6, and 1×4. Validation grades are 64×7.

These checks catch structural defects, missing proofs, and obvious incomplete or contaminated solutions. They are not a full human re-grade of every olympiad proof.

## Lengths

Character counts and `cl100k_base` token counts for the final splits:

| Split | Proof chars median / mean / max | Full assistant tokens median / mean / max |
| --- | --- | --- |
| Train | 3,545 / 3,823 / 12,431 | 26,352 / 27,072 / 68,297 |
| Validation | 3,746 / 3,948 / 9,777 | 28,790 / 30,798 / 57,333 |

Most full assistant traces exceed 8k tokens, so Phase 3 LoRA will need a long context window or a proof-only target.

## Load

```python
from datasets import load_dataset

train = load_dataset("parquet", data_files="data/data.parquet", split="train")
val = load_dataset("parquet", data_files="data/val.parquet", split="train")
```
