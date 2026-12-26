# Research-Project-2

This repository contains `data/`, a 256-problem dataset sampled from Hugging Face [`lm-provers/FineProofs-SFT`](https://huggingface.co/datasets/lm-provers/FineProofs-SFT).

The subset was drawn with random seed `42`: 64 problems each from Algebra, Combinatorics, Geometry, and Number Theory. All 256 problems are unique. The source split was checked for USAMO 2025 and USAMO 2026 problems; none were present.

## Files

| File | Description |
| --- | --- |
| `data/data.parquet` | Gzip-compressed Parquet copy of the 256 problems |
| `data/data.jsonl` | JSON Lines copy of the same 256 problems |

## Schema

| Column | Type | Description |
| --- | --- | --- |
| `problem` | string | Problem statement |
| `reasoning_content` | string | Chain-of-thought reasoning trace |
| `proof` | string | Formal proof / solution |
| `category` | string | Algebra, Combinatorics, Geometry, or Number Theory |
| `competition` | string | Source competition and year, when available |
| `gemini-3-pro-grade` | int | Gemini-3-Pro grade on a 0–7 scale |
| `qwen3-4b-thinking-reward@128` | float | Mean reward / difficulty score |
| `source` | string | `olympiads` or `aops` |
| `messages` | list | Chat-format conversation with reasoning tags |

## Load

```python
from datasets import load_dataset

ds = load_dataset("parquet", data_files="data/data.parquet", split="train")
# or
ds = load_dataset("json", data_files="data/data.jsonl", split="train")
```
