# data

Stratified 256-problem subset of FineProofs-SFT.

- 64 problems from each of Algebra, Combinatorics, Geometry, and Number Theory
- Random seed: 42
- Exact `category` matches only
- 256 unique problems, 0 duplicates
- No USAMO 2025 or USAMO 2026 problems were present in the source split

Files:

- `data.parquet` — gzip Parquet, 11.06 MB
- `data.jsonl` — JSON Lines, 43.53 MB
- `sample_report.json` — seed, pool sizes, sampled counts

```python
from datasets import load_dataset

ds = load_dataset("parquet", data_files="data/data.parquet", split="train")
```

Rebuild from the local FineProofs-SFT shards:

```bash
python scripts/sample_data.py --seed 42
```
