#!/usr/bin/env python3
"""Build manual review queues for model-name mapping."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric" / "model_name_mapping.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric" / "mapping_review"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    mapping = pd.read_csv(INPUT_PATH)

    high_risk = mapping[mapping["mapping_method"].isin(["fuzzy", "stripped_exact"])].copy()
    high_risk["review_status"] = "pending"
    high_risk["review_note"] = ""

    medium_risk = mapping[mapping["mapping_method"] == "normalized_exact"].copy()
    medium_risk["review_status"] = "pending"
    medium_risk["review_note"] = ""

    ne_only = mapping[mapping["mapping_method"] == "ne_only"].copy()
    icauto_only = mapping[mapping["mapping_method"] == "icauto_only"].copy()

    high_risk.to_csv(OUTPUT_DIR / "mapping_review_high_risk.csv", index=False, encoding="utf-8-sig")
    medium_risk.to_csv(OUTPUT_DIR / "mapping_review_medium_risk.csv", index=False, encoding="utf-8-sig")
    ne_only.to_csv(OUTPUT_DIR / "mapping_ne_only.csv", index=False, encoding="utf-8-sig")
    icauto_only.to_csv(OUTPUT_DIR / "mapping_icauto_only.csv", index=False, encoding="utf-8-sig")

    summary = {
        "high_risk_count": int(len(high_risk)),
        "medium_risk_count": int(len(medium_risk)),
        "ne_only_count": int(len(ne_only)),
        "icauto_only_count": int(len(icauto_only)),
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
