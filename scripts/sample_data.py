#!/usr/bin/env python3
"""Build the stratified 256-problem `data` subset from FineProofs-SFT.

Sampling rules:
- Keep only exact category labels: Algebra, Combinatorics, Geometry, Number Theory.
- Drop any USAMO 2025 or USAMO 2026 problems if they appear.
- Draw 64 problems from each of the 4 categories with random seed 42.
- Write data/data.parquet and data/data.jsonl.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from datasets import Dataset, load_dataset

CATEGORIES = ("Algebra", "Combinatorics", "Geometry", "Number Theory")
PER_CATEGORY = 64
SEED = 42
USAMO_YEAR_RE = re.compile(
    r"(USAMO[\s\-_/]*202[56]|202[56][\s\-_/]*USAMO)",
    re.IGNORECASE,
)


def load_source(source: Path | None) -> Dataset:
    if source is None:
        local = Path("FineProofs-SFT")
        parquet_files = sorted(local.glob("train-*-of-*.parquet"))
        if parquet_files:
            return load_dataset(
                "parquet",
                data_files=[str(p) for p in parquet_files],
                split="train",
            )
        return load_dataset("lm-provers/FineProofs-SFT", split="train")
    if source.is_dir():
        parquet_files = sorted(source.glob("train-*-of-*.parquet"))
        if parquet_files:
            return load_dataset(
                "parquet",
                data_files=[str(p) for p in parquet_files],
                split="train",
            )
        return Dataset.load_from_disk(str(source))
    return load_dataset("parquet", data_files=str(source), split="train")


def is_usamo_2025_or_2026(row: dict) -> bool:
    blob = " | ".join(
        [
            str(row.get("competition") or ""),
            str(row.get("source") or ""),
            str(row.get("problem") or "")[:1000],
        ]
    )
    return bool(USAMO_YEAR_RE.search(blob))


def sample_subset(ds: Dataset, seed: int = SEED) -> tuple[Dataset, dict]:
    usamo_hits = [i for i, row in enumerate(ds) if is_usamo_2025_or_2026(row)]
    eligible_idx = [i for i in range(len(ds)) if i not in set(usamo_hits)]

    by_category: dict[str, list[int]] = {c: [] for c in CATEGORIES}
    for i in eligible_idx:
        category = ds[i]["category"]
        if category in by_category:
            by_category[category].append(i)

    rng = random.Random(seed)
    chosen: list[int] = []
    sampled_counts = {}
    for category in CATEGORIES:
        pool = by_category[category]
        if len(pool) < PER_CATEGORY:
            raise SystemExit(
                f"Category {category!r} has only {len(pool)} eligible problems; "
                f"need {PER_CATEGORY}."
            )
        picked = rng.sample(pool, PER_CATEGORY)
        picked.sort()
        chosen.extend(picked)
        sampled_counts[category] = len(picked)

    subset = ds.select(chosen)
    problems = list(subset["problem"])
    report = {
        "seed": seed,
        "per_category": PER_CATEGORY,
        "source_rows": len(ds),
        "usamo_2025_2026_removed": len(usamo_hits),
        "usamo_2025_2026_indices": usamo_hits,
        "eligible_counts": {c: len(by_category[c]) for c in CATEGORIES},
        "sampled_counts": sampled_counts,
        "total_sampled": len(subset),
        "unique_problems": len(set(problems)),
        "duplicate_problems": len(problems) - len(set(problems)),
        "category_counts": dict(Counter(subset["category"])),
    }
    if report["total_sampled"] != PER_CATEGORY * len(CATEGORIES):
        raise SystemExit(f"Expected 256 rows, got {report['total_sampled']}")
    if report["duplicate_problems"] != 0:
        raise SystemExit("Sampled subset contains duplicate problems")
    if report["category_counts"] != {c: PER_CATEGORY for c in CATEGORIES}:
        raise SystemExit(f"Unexpected category counts: {report['category_counts']}")
    return subset, report


def write_outputs(subset: Dataset, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = out_dir / "data.parquet"
    jsonl_path = out_dir / "data.jsonl"

    table = dataset_to_table(subset)
    if table.num_rows != len(subset):
        raise SystemExit(
            f"Parquet materialization wrote {table.num_rows} rows; expected {len(subset)}."
        )
    pq.write_table(table, parquet_path, compression="gzip")

    with jsonl_path.open("w", encoding="utf-8") as fh:
        for row in subset:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    files = {}
    for path in (parquet_path, jsonl_path):
        size = path.stat().st_size
        files[path.name] = {
            "path": str(path),
            "bytes": size,
            "mb": round(size / 1024 / 1024, 2),
        }
        if size > 50 * 1024 * 1024:
            raise SystemExit(
                f"{path} is {size / 1024 / 1024:.2f} MB, which exceeds 50 MB."
            )
    return files


def dataset_to_table(ds: Dataset) -> pa.Table:
    # Materialize through the Arrow view so Dataset.select()/filter() indices
    # are applied. Reading ds.data.table can return the unfiltered parent table.
    table = ds.with_format("arrow")[:]
    if not isinstance(table, pa.Table):
        table = pa.Table.from_pylist(ds.to_list())
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help="Local FineProofs-SFT directory or parquet file. Defaults to ./FineProofs-SFT.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data"),
        help="Output directory for the 256-problem subset.",
    )
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    ds = load_source(args.source)
    subset, report = sample_subset(ds, seed=args.seed)
    files = write_outputs(subset, args.out_dir)
    report["files"] = files
    report_path = args.out_dir / "sample_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
