# FineProofs-SFT

Local copy of [`lm-provers/FineProofs-SFT`](https://huggingface.co/datasets/lm-provers/FineProofs-SFT), default configuration (`train`, unique problems).

- Rows: 4,281
- Format: gzip-compressed Parquet shards named `train-XXXXX-of-00008.parquet`
- Schema and category counts: see the repository root `README.md`
- Rebuild: `python scripts/download_fineproofs_sft.py`

```python
from datasets import load_dataset

ds = load_dataset(
    "parquet",
    data_files="FineProofs-SFT/train-*-of-*.parquet",
    split="train",
)
```
