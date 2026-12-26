#!/usr/bin/env python3
"""Download lm-provers/FineProofs-SFT (default config) and save sharded Parquet.

The Hugging Face default split currently contains 4,281 unique problems. The
original Hub parquet shards are ~171-175 MB each, which exceeds GitHub's 100 MB
file limit, so this script rewrites the split as gzip-compressed shards kept
well under 50 MB.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from datasets import load_dataset

DATASET_ID = "lm-provers/FineProofs-SFT"
DEFAULT_SHARDS = 8
COMPRESSION = "gzip"
MAX_SHARD_BYTES = 50 * 1024 * 1024


def dataset_to_table(ds) -> pa.Table:
    # Materialize through the Arrow view so Dataset.select()/filter() indices
    # are applied. Reading ds.data.table can return the unfiltered parent table.
    table = ds.with_format("arrow")[:]
    if not isinstance(table, pa.Table):
        table = pa.Table.from_pylist(ds.to_list())
    return table


def write_shards(table: pa.Table, out_dir: Path, num_shards: int) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("train-*-of-*.parquet"):
        old.unlink()

    n = table.num_rows
    records = []
    for i in range(num_shards):
        start = i * n // num_shards
        end = (i + 1) * n // num_shards
        shard = table.slice(start, end - start)
        name = f"train-{i:05d}-of-{num_shards:05d}.parquet"
        path = out_dir / name
        pq.write_table(shard, path, compression=COMPRESSION)
        size = path.stat().st_size
        if size > MAX_SHARD_BYTES:
            raise SystemExit(
                f"{path} is {size / 1024 / 1024:.2f} MB, which exceeds the "
                f"{MAX_SHARD_BYTES / 1024 / 1024:.0f} MB shard budget. "
                "Increase --shards and retry."
            )
        records.append(
            {
                "path": str(path),
                "rows": shard.num_rows,
                "bytes": size,
                "mb": round(size / 1024 / 1024, 2),
            }
        )
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("FineProofs-SFT"),
        help="Directory for sharded parquet files.",
    )
    parser.add_argument(
        "--shards",
        type=int,
        default=DEFAULT_SHARDS,
        help="Number of parquet shards to write.",
    )
    args = parser.parse_args()

    ds = load_dataset(DATASET_ID, split="train")
    table = dataset_to_table(ds)
    records = write_shards(table, args.out_dir, args.shards)

    summary = {
        "dataset": DATASET_ID,
        "config": "default",
        "split": "train",
        "rows": table.num_rows,
        "unique_problems": len(set(ds["problem"])),
        "columns": ds.column_names,
        "compression": COMPRESSION,
        "shards": records,
        "total_bytes": sum(r["bytes"] for r in records),
    }
    summary_path = args.out_dir / "download_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
