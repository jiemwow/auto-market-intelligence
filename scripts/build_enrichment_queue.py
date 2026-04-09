#!/usr/bin/env python3
"""Build a priority queue for registration-only models that need metadata enrichment."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
INTEGRATED_DIR = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric"
MART_DIR = PROJECT_ROOT / "data" / "marts" / "dual_metric"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "enrichment_queues"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    model_master = pd.read_csv(INTEGRATED_DIR / "model_master.csv")
    latest_snapshot = pd.read_csv(MART_DIR / "latest_model_snapshot.csv")
    latest_summary = json.loads((MART_DIR / "latest_summary.json").read_text(encoding="utf-8"))

    queue = latest_snapshot[latest_snapshot["source_presence"] == "registration_only"].copy()
    queue = queue.merge(
        model_master[
            [
                "canonical_model_name",
                "ne_model_name",
                "brand_name",
                "manufacturer_name",
                "vehicle_type_text",
                "body_structure_text",
                "mapping_method",
                "mapping_confidence",
                "ne_total_registration_volume",
            ]
        ],
        on="canonical_model_name",
        how="left",
        suffixes=("", "_master"),
    )
    queue["missing_brand"] = queue["brand_name"].isna()
    queue["missing_manufacturer"] = queue["manufacturer_name"].isna()
    queue["missing_vehicle_type"] = queue["vehicle_type_text"].isna()
    queue["priority_tier"] = pd.cut(
        queue["registration_volume"],
        bins=[-1, 999, 4999, 9999, float("inf")],
        labels=["P3", "P2", "P1", "P0"],
    )
    queue = queue.sort_values(["registration_volume", "canonical_model_name"], ascending=[False, True]).reset_index(drop=True)

    out_cols = [
        "canonical_model_name",
        "ne_model_name",
        "registration_volume",
        "priority_tier",
        "missing_brand",
        "missing_manufacturer",
        "missing_vehicle_type",
        "brand_name",
        "manufacturer_name",
        "vehicle_type_text",
        "body_structure_text",
        "mapping_method",
        "mapping_confidence",
        "ne_total_registration_volume",
    ]
    queue[out_cols].to_csv(OUTPUT_DIR / "registration_only_priority_enrichment.csv", index=False, encoding="utf-8-sig")

    summary = {
        "latest_registration_period": latest_summary["latest_registration_period"],
        "queue_model_count": int(len(queue)),
        "p0_count": int((queue["priority_tier"] == "P0").sum()),
        "p1_count": int((queue["priority_tier"] == "P1").sum()),
        "p2_count": int((queue["priority_tier"] == "P2").sum()),
        "p3_count": int((queue["priority_tier"] == "P3").sum()),
        "missing_brand_count": int(queue["missing_brand"].sum()),
        "missing_manufacturer_count": int(queue["missing_manufacturer"].sum()),
        "top10_models": queue[out_cols].head(10).to_dict(orient="records"),
    }
    (OUTPUT_DIR / "registration_only_priority_enrichment_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
