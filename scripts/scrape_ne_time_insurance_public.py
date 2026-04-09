#!/usr/bin/env python3
"""Durable scraper for NE时代 public insurance model time series."""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path
from typing import Any

import requests


BASE_URL = "https://api.ne-time.cn"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
    )
}
SERIES_FIELDS = ["model", "period", "registration_volume", "record_count", "source"]
COVERAGE_FIELDS = [
    "model",
    "series_row_count",
    "first_period",
    "last_period",
    "total_registration_volume",
]
ERROR_FIELDS = ["model", "error"]


def build_session() -> requests.Session:
    session = requests.Session()
    session.trust_env = False
    session.headers.update(DEFAULT_HEADERS)
    return session


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def append_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    file_exists = path.exists()
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(rows)


def read_completed_models(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return {row["model"] for row in reader if row.get("model")}


def post_form(
    session: requests.Session,
    endpoint: str,
    payload: dict[str, Any],
    retries: int,
    timeout_seconds: int,
    request_sleep_seconds: float,
) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            response = session.post(
                f"{BASE_URL}{endpoint}",
                data=payload,
                timeout=timeout_seconds,
            )
            response.raise_for_status()
            if request_sleep_seconds > 0:
                time.sleep(request_sleep_seconds)
            return response.json()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt == retries:
                break
            time.sleep(max(1.0, request_sleep_seconds) * attempt)
    raise RuntimeError(f"POST {endpoint} failed after {retries} attempts: {last_error}")


def fetch_model_pool(
    session: requests.Session,
    model_source: str,
    month: str,
    retries: int,
    timeout_seconds: int,
    request_sleep_seconds: float,
) -> list[str]:
    if model_source == "groups":
        payload = post_form(
            session,
            "/web/insurance/groups",
            {"begin": month, "end": month},
            retries=retries,
            timeout_seconds=timeout_seconds,
            request_sleep_seconds=request_sleep_seconds,
        )
        return [item["key"] for item in payload.get("obj", {}).get("vehicle", [])]

    payload = post_form(
        session,
        "/web/insurance/data_preview",
        {"begin": month, "end": month, "groups": "vehicle"},
        retries=retries,
        timeout_seconds=timeout_seconds,
        request_sleep_seconds=request_sleep_seconds,
    )
    return [item["key"] for item in payload.get("obj", {}).get("sum", [])]


def fetch_vehicle_series(
    session: requests.Session,
    vehicle: str,
    begin: str,
    end: str,
    retries: int,
    timeout_seconds: int,
    request_sleep_seconds: float,
) -> list[dict[str, Any]]:
    payload = post_form(
        session,
        "/web/insurance/data_preview",
        {"begin": begin, "end": end, "vehicle": vehicle},
        retries=retries,
        timeout_seconds=timeout_seconds,
        request_sleep_seconds=request_sleep_seconds,
    )
    rows = payload.get("obj", {}).get("sum", [])
    return [
        {
            "model": vehicle,
            "period": item["key"][:7],
            "registration_volume": int(float(item["sum"])),
            "record_count": int(float(item.get("count", 0))),
            "source": "ne_time_insurance_public",
        }
        for item in rows
    ]


def coverage_row(model: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "model": model,
        "series_row_count": len(rows),
        "first_period": rows[0]["period"] if rows else "",
        "last_period": rows[-1]["period"] if rows else "",
        "total_registration_volume": sum(row["registration_volume"] for row in rows),
    }


def write_state(
    path: Path,
    *,
    month: str,
    begin: str,
    end: str,
    model_source: str,
    total_target_models: int,
    completed_models: int,
    error_models: int,
) -> None:
    state = {
        "snapshot_month": month,
        "series_begin": begin,
        "series_end": end,
        "model_source": model_source,
        "total_target_models": total_target_models,
        "completed_models": completed_models,
        "error_models": error_models,
        "updated_at_epoch": time.time(),
    }
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape NE时代 public insurance model time series.")
    parser.add_argument("--month", default="2026-02", help="Snapshot month, format YYYY-MM")
    parser.add_argument("--begin", default="2025-01", help="Series begin month, format YYYY-MM")
    parser.add_argument("--end", default="2026-02", help="Series end month, format YYYY-MM")
    parser.add_argument(
        "--model-source",
        choices=["active", "groups"],
        default="active",
        help="Choose active current-month models or the broader groups vehicle pool",
    )
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on models to fetch")
    parser.add_argument(
        "--flush-every",
        type=int,
        default=25,
        help="Flush rows to disk every N models",
    )
    parser.add_argument(
        "--request-sleep",
        type=float,
        default=0.35,
        help="Sleep duration after each request",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Retry count for each request",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=20,
        help="Timeout per request in seconds",
    )
    parser.add_argument(
        "--output-dir",
        default=(
            "/Users/jiem/Documents/New project/Car Sales Data Anaylist/"
            "data/processed/ne_time_insurance_public_full"
        ),
        help="Output directory",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    ensure_dir(output_dir)

    series_path = output_dir / "vehicle_monthly_series.csv"
    coverage_path = output_dir / "vehicle_monthly_series_coverage.csv"
    error_path = output_dir / "series_errors.csv"
    state_path = output_dir / "run_state.json"

    session = build_session()
    model_pool = fetch_model_pool(
        session,
        model_source=args.model_source,
        month=args.month,
        retries=args.retries,
        timeout_seconds=args.timeout_seconds,
        request_sleep_seconds=args.request_sleep,
    )
    if args.limit is not None:
        model_pool = model_pool[: args.limit]

    completed = read_completed_models(coverage_path)
    failed = read_completed_models(error_path)
    remaining_models = [model for model in model_pool if model not in completed and model not in failed]

    batch_series: list[dict[str, Any]] = []
    batch_coverage: list[dict[str, Any]] = []
    batch_errors: list[dict[str, Any]] = []
    processed_since_flush = 0

    for index, model in enumerate(remaining_models, start=1):
        try:
            rows = fetch_vehicle_series(
                session,
                vehicle=model,
                begin=args.begin,
                end=args.end,
                retries=args.retries,
                timeout_seconds=args.timeout_seconds,
                request_sleep_seconds=args.request_sleep,
            )
            batch_series.extend(rows)
            batch_coverage.append(coverage_row(model, rows))
        except Exception as exc:  # noqa: BLE001
            batch_errors.append({"model": model, "error": str(exc)})

        processed_since_flush += 1
        if processed_since_flush >= args.flush_every or index == len(remaining_models):
            append_csv(series_path, SERIES_FIELDS, batch_series)
            append_csv(coverage_path, COVERAGE_FIELDS, batch_coverage)
            append_csv(error_path, ERROR_FIELDS, batch_errors)

            batch_series.clear()
            batch_coverage.clear()
            batch_errors.clear()
            processed_since_flush = 0

            completed_count = len(read_completed_models(coverage_path))
            error_count = len(read_completed_models(error_path))
            write_state(
                state_path,
                month=args.month,
                begin=args.begin,
                end=args.end,
                model_source=args.model_source,
                total_target_models=len(model_pool),
                completed_models=completed_count,
                error_models=error_count,
            )
            print(
                json.dumps(
                    {
                        "progress_models_done": completed_count,
                        "progress_models_error": error_count,
                        "progress_total_target": len(model_pool),
                        "last_model": model,
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
