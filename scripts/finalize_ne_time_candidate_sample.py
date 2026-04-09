#!/usr/bin/env python3
"""Merge initial candidate sample probe and retry results into a final summary."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
INPUT_DIR = PROJECT_ROOT / "data" / "processed" / "ne_time_candidate_sample"


def main() -> None:
    base_path = INPUT_DIR / "candidate_history_probe.csv"
    retry_path = INPUT_DIR / "candidate_history_probe_error_retries.csv"
    error_path = INPUT_DIR / "candidate_history_probe_errors.csv"

    base_df = pd.read_csv(base_path)
    retry_df = pd.read_csv(retry_path) if retry_path.exists() else pd.DataFrame()
    error_df = pd.read_csv(error_path) if error_path.exists() else pd.DataFrame()

    retried_ok = retry_df[retry_df.get("retry_ok", False) == True].copy()  # noqa: E712
    unresolved_retry = retry_df[retry_df.get("retry_ok", False) != True].copy()  # noqa: E712

    if not retried_ok.empty:
        base_df = base_df[~base_df["ne_candidate_model_name"].isin(retried_ok["ne_candidate_model_name"])]
        retry_cols = [
            "ne_candidate_model_name",
            "history_month_count",
            "history_total_registration_volume",
            "has_history",
            "first_history_period",
            "last_history_period",
        ]
        base_df = pd.concat([base_df, retried_ok[retry_cols]], ignore_index=True)

    final_df = base_df.sort_values(
        ["has_history", "history_total_registration_volume", "ne_candidate_model_name"],
        ascending=[False, False, True],
    ).reset_index(drop=True)

    unresolved_errors = error_df.copy()
    if not unresolved_retry.empty:
        unresolved_errors = pd.concat(
            [
                error_df[~error_df["ne_candidate_model_name"].isin(retried_ok["ne_candidate_model_name"])],
                unresolved_retry[["ne_candidate_model_name", "error"]],
            ],
            ignore_index=True,
        ).drop_duplicates(subset=["ne_candidate_model_name"], keep="last")
    elif not error_df.empty:
        unresolved_errors = error_df[~error_df["ne_candidate_model_name"].isin(retried_ok["ne_candidate_model_name"])]

    final_path = INPUT_DIR / "candidate_history_probe_final.csv"
    final_df.to_csv(final_path, index=False, encoding="utf-8-sig")

    unresolved_path = INPUT_DIR / "candidate_history_probe_unresolved_errors.csv"
    if unresolved_errors.empty:
        if unresolved_path.exists():
            unresolved_path.unlink()
    else:
        unresolved_errors.to_csv(unresolved_path, index=False, encoding="utf-8-sig")

    summary = {
        "sample_limit": int(len(final_df) + len(unresolved_errors)),
        "final_success_count": int(len(final_df)),
        "final_error_count": int(len(unresolved_errors)),
        "has_history_count": int(final_df["has_history"].sum()) if not final_df.empty else 0,
        "zero_history_count": int((~final_df["has_history"]).sum()) if not final_df.empty else 0,
        "history_share_pct": round(float(final_df["has_history"].mean() * 100), 2) if not final_df.empty else 0.0,
        "retried_success_count": int(len(retried_ok)),
        "top_models_with_history": final_df[final_df["has_history"]]
        .head(15)[
            [
                "ne_candidate_model_name",
                "history_month_count",
                "history_total_registration_volume",
                "first_history_period",
                "last_history_period",
            ]
        ]
        .to_dict(orient="records"),
    }
    (INPUT_DIR / "summary_final.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
