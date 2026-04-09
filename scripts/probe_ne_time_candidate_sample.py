#!/usr/bin/env python3
"""Probe historical availability for NE groups candidate-only models."""

from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric" / "ne_time_groups_candidate_only.csv"


def build_session() -> requests.Session:
    s = requests.Session()
    s.trust_env = False
    s.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
            )
        }
    )
    return s


def fetch_model(model: str, begin: str, end: str) -> dict:
    s = build_session()
    r = s.post(
        "https://api.ne-time.cn/web/insurance/data_preview",
        data={"begin": begin, "end": end, "vehicle": model},
        timeout=45,
    )
    obj = r.json().get("obj", {})
    rows = obj.get("sum", [])
    total = sum(int(float(item.get("sum", 0))) for item in rows)
    return {
        "ne_candidate_model_name": model,
        "history_month_count": len(rows),
        "history_total_registration_volume": total,
        "has_history": total > 0,
        "first_history_period": rows[0]["key"][:7] if rows else "",
        "last_history_period": rows[-1]["key"][:7] if rows else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--begin", default="2025-01")
    parser.add_argument("--end", default="2026-02")
    parser.add_argument(
        "--output-dir",
        default=str(PROJECT_ROOT / "data" / "processed" / "ne_time_candidate_sample"),
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    candidates = pd.read_csv(INPUT_PATH)["ne_candidate_model_name"].dropna().astype(str).tolist()[: args.limit]

    results = []
    errors = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {executor.submit(fetch_model, model, args.begin, args.end): model for model in candidates}
        for future in as_completed(future_map):
            model = future_map[future]
            try:
                results.append(future.result())
            except Exception as exc:  # noqa: BLE001
                errors.append({"ne_candidate_model_name": model, "error": str(exc)})
            time.sleep(0.15)

    result_df = pd.DataFrame(results).sort_values(
        ["has_history", "history_total_registration_volume", "ne_candidate_model_name"],
        ascending=[False, False, True],
    )
    error_df = pd.DataFrame(errors)

    result_df.to_csv(output_dir / "candidate_history_probe.csv", index=False, encoding="utf-8-sig")
    if not error_df.empty:
        error_df.to_csv(output_dir / "candidate_history_probe_errors.csv", index=False, encoding="utf-8-sig")

    summary = {
        "sample_limit": args.limit,
        "sample_success_count": int(len(result_df)),
        "sample_error_count": int(len(error_df)),
        "has_history_count": int(result_df["has_history"].sum()) if not result_df.empty else 0,
        "zero_history_count": int((~result_df["has_history"]).sum()) if not result_df.empty else 0,
        "history_share_pct": round(float(result_df["has_history"].mean() * 100), 2) if not result_df.empty else 0.0,
        "begin": args.begin,
        "end": args.end,
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
