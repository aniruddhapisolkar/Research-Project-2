# Research-Project-2

This repository stores the Hugging Face dataset [`lm-provers/FineProofs-SFT`](https://huggingface.co/datasets/lm-provers/FineProofs-SFT) and a stratified 256-problem subset named `data`.

## Layout

| Path | Contents |
| --- | --- |
| `FineProofs-SFT/` | Full default FineProofs-SFT split, saved as gzip-compressed Parquet shards |
| `data/` | 256 randomly sampled problems: 64 each from Algebra, Combinatorics, Geometry, and Number Theory |
| `scripts/download_fineproofs_sft.py` | Download the Hub dataset and rewrite it as GitHub-safe shards |
| `scripts/sample_data.py` | Rebuild the stratified `data` subset with a fixed seed |

## FineProofs-SFT

- Source: `lm-provers/FineProofs-SFT`, default configuration, `train` split
- Rows in this copy: **4,281** unique problems (the live Hub default split; the dataset card mentions 4,300)
- License: Apache 2.0
- Original Hub parquet shards are about 171–175 MB each, which exceeds GitHub's 100 MB file limit. This repo stores the same rows as 8 gzip Parquet shards, each under 30 MB.

### Schema

| Column | Type | Description |
| --- | --- | --- |
| `problem` | string | Problem statement |
| `reasoning_content` | string | Chain-of-thought reasoning trace |
| `proof` | string | Formal proof / solution |
| `category` | string | Problem category label |
| `competition` | string | Source competition and year, when available |
| `gemini-3-pro-grade` | int | Gemini-3-Pro grade on a 0–7 scale |
| `qwen3-4b-thinking-reward@128` | float | Mean reward / difficulty score |
| `source` | string | `olympiads` or `aops` |
| `messages` | list | Chat-format conversation with reasoning tags |

### Category column

The category field is named `category`. Exact labels for the four olympiad domains used here:

| Category | Count |
| --- | ---: |
| Algebra | 644 |
| Combinatorics | 813 |
| Geometry | 1,011 |
| Number Theory | 1,132 |

Other exact labels in the full split: Inequalities (390), Calculus (105), Logic and Puzzles (11), Other (5), missing (10). Another 160 rows have noisy free-text category values and are excluded from sampling.

### USAMO 2025 / 2026 check

No USAMO 2025 or USAMO 2026 problems were found in competition names, source, or problem text. USAMO rows in this split run from `USAMO-1996` through `USAMO-2020`. Nothing was removed for that filter.

### Load FineProofs-SFT

```python
from datasets import load_dataset

ds = load_dataset(
    "parquet",
    data_files="FineProofs-SFT/train-*-of-*.parquet",
    split="train",
)
```

### File sizes

| File | Bytes | Size |
| --- | ---: | ---: |
| `FineProofs-SFT/train-00000-of-00008.parquet` | 25,054,028 | 23.89 MB |
| `FineProofs-SFT/train-00001-of-00008.parquet` | 29,185,422 | 27.83 MB |
| `FineProofs-SFT/train-00002-of-00008.parquet` | 25,210,929 | 24.04 MB |
| `FineProofs-SFT/train-00003-of-00008.parquet` | 22,837,478 | 21.78 MB |
| `FineProofs-SFT/train-00004-of-00008.parquet` | 24,682,742 | 23.54 MB |
| `FineProofs-SFT/train-00005-of-00008.parquet` | 30,986,097 | 29.55 MB |
| `FineProofs-SFT/train-00006-of-00008.parquet` | 23,684,138 | 22.59 MB |
| `FineProofs-SFT/train-00007-of-00008.parquet` | 19,851,248 | 18.93 MB |

## Stratified subset: `data`

`data/` is a separate 256-problem dataset sampled from FineProofs-SFT:

- 64 Algebra + 64 Combinatorics + 64 Geometry + 64 Number Theory
- Random seed: **42**
- Sampling uses exact `category` matches only
- 256 unique problems, 0 duplicates

| File | Bytes | Size |
| --- | ---: | ---: |
| `data/data.parquet` | 11,595,111 | 11.06 MB |
| `data/data.jsonl` | 45,648,386 | 43.53 MB |
| `data/sample_report.json` | 784 | metadata |

### Load `data`

```python
from datasets import load_dataset

# Parquet
ds = load_dataset("parquet", data_files="data/data.parquet", split="train")

# JSONL
ds = load_dataset("json", data_files="data/data.jsonl", split="train")
```

## Rebuild

```bash
pip install -r requirements.txt
python scripts/download_fineproofs_sft.py
python scripts/sample_data.py --seed 42
```
