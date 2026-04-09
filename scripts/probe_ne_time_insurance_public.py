#!/usr/bin/env python3
"""Probe NE时代 public insurance endpoints and optionally fetch model time series."""

from __future__ import annotations

import argparse
import csv
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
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


def build_session() -> requests.Session:
    session = requests.Session()
    session.trust_env = False
    session.headers.update(DEFAULT_HEADERS)
    return session


def post_form(
    session: requests.Session,
    endpoint: str,
    payload: dict[str, Any],
    retries: int = 3,
    backoff_seconds: float = 0.75,
) -> dict[str, Any]:
    url = f"{BASE_URL}{endpoint}"
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            response = session.post(url, data=payload, timeout=45)
            response.raise_for_status()
            return response.json()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt == retries:
                break
            time.sleep(backoff_seconds * attempt)
    raise RuntimeError(f"POST {endpoint} failed after {retries} attempts: {last_error}")


def fetch_groups(session: requests.Session, month: str) -> dict[str, Any]:
    return post_form(session, "/web/insurance/groups", {"begin": month, "end": month})


def fetch_vehicle_active_month(
    session: requests.Session,
    month: str,
) -> dict[str, Any]:
    return post_form(
        session,
        "/web/insurance/data_preview",
        {"begin": month, "end": month, "groups": "vehicle"},
    )


def fetch_vehicle_series(
    session: requests.Session,
    vehicle: str,
    begin: str,
    end: str,
) -> dict[str, Any]:
    return post_form(
        session,
        "/web/insurance/data_preview",
        {"begin": begin, "end": end, "vehicle": vehicle},
    )


def month_key(raw: str) -> str:
    return raw[:7]


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def append_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    if not rows:
        return
    file_exists = path.exists()
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for row in rows:
            writer.writerow(row)


def read_existing_models(path: Path, field: str) -> set[str]:
    if not path.exists():
        return set()
    models: set[str] = set()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            value = (row.get(field) or "").strip()
            if value:
                models.add(value)
    return models


def run_series_fetch_incremental(
    vehicles: list[str],
    begin: str,
    end: str,
    workers: int,
    batch_size: int,
    sleep_seconds: float,
    coverage_path: Path,
    series_path: Path,
    error_path: Path,
    progress_path: Path,
) -> tuple[int, int, int]:
    completed_models = read_existing_models(coverage_path, "model")
    errored_models = read_existing_models(error_path, "model")
    pending = [vehicle for vehicle in vehicles if vehicle not in completed_models]
    total_success = len(completed_models)
    total_errors = len(errored_models)
    total_rows = 0
    if series_path.exists():
        with series_path.open("r", encoding="utf-8", newline="") as handle:
            total_rows = max(sum(1 for _ in handle) - 1, 0)

    series_fields = ["model", "period", "registration_volume", "record_count", "source"]
    coverage_fields = ["model", "series_row_count", "first_period", "last_period", "total_registration_volume"]
    error_fields = ["model", "error"]

    def task(vehicle: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        local_session = build_session()
        payload = fetch_vehicle_series(local_session, vehicle, begin, end)
        obj = payload.get("obj", {})
        raw_rows = obj.get("sum", [])
        monthly_rows = [
            {
                "model": vehicle,
                "period": month_key(item["key"]),
                "registration_volume": int(float(item["sum"])),
                "record_count": int(float(item.get("count", 0))),
                "source": "ne_time_insurance_public",
            }
            for item in raw_rows
        ]
        coverage = {
            "model": vehicle,
            "series_row_count": len(monthly_rows),
            "first_period": monthly_rows[0]["period"] if monthly_rows else "",
            "last_period": monthly_rows[-1]["period"] if monthly_rows else "",
            "total_registration_volume": sum(item["registration_volume"] for item in monthly_rows),
        }
        return monthly_rows, coverage

    for batch_start in range(0, len(pending), batch_size):
        batch = pending[batch_start : batch_start + batch_size]
        batch_series_rows: list[dict[str, Any]] = []
        batch_coverage_rows: list[dict[str, Any]] = []
        batch_error_rows: list[dict[str, Any]] = []
        lock = threading.Lock()

        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_map = {executor.submit(task, vehicle): vehicle for vehicle in batch}
            for future in as_completed(future_map):
                vehicle = future_map[future]
                try:
                    monthly_rows, coverage = future.result()
                    with lock:
                        batch_series_rows.extend(monthly_rows)
                        batch_coverage_rows.append(coverage)
                        total_success += 1
                        total_rows += len(monthly_rows)
                except Exception as exc:  # noqa: BLE001
                    batch_error_rows.append({"model": vehicle, "error": str(exc)})
                    total_errors += 1

        batch_series_rows.sort(key=lambda row: (row["model"], row["period"]))
        batch_coverage_rows.sort(key=lambda row: row["model"])
        batch_error_rows.sort(key=lambda row: row["model"])

        append_csv(series_path, batch_series_rows, series_fields)
        append_csv(coverage_path, batch_coverage_rows, coverage_fields)
        append_csv(error_path, batch_error_rows, error_fields)

        progress = {
            "last_updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_target_models": len(vehicles),
            "pending_model_count": max(len(vehicles) - total_success, 0),
            "completed_model_count": total_success,
            "error_model_count": total_errors,
            "series_row_count": total_rows,
            "current_batch_size": len(batch),
            "workers": workers,
            "sleep_seconds": sleep_seconds,
        }
        progress_path.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")

        print(
            json.dumps(
                {
                    "batch_finished": True,
                    "batch_start_index": batch_start,
                    "batch_size": len(batch),
                    "completed_model_count": total_success,
                    "error_model_count": total_errors,
                    "series_row_count": total_rows,
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
        if sleep_seconds > 0 and batch_start + batch_size < len(pending):
            time.sleep(sleep_seconds)

    return total_success, total_errors, total_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Probe NE时代 public insurance endpoints and export coverage snapshots."
    )
    parser.add_argument("--month", default="2026-02", help="Snapshot month, format YYYY-MM")
    parser.add_argument(
        "--begin",
        default="2025-01",
        help="Monthly series begin month, format YYYY-MM",
    )
    parser.add_argument(
        "--end",
        default="2026-02",
        help="Monthly series end month, format YYYY-MM",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        help="Concurrent workers for monthly series fetch",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=20,
        help="Models per batch before a short sleep",
    )
    parser.add_argument(
        "--sleep-seconds",
        type=float,
        default=2.5,
        help="Sleep duration between batches",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional limit on active vehicles for monthly series fetch",
    )
    parser.add_argument(
        "--skip-series",
        action="store_true",
        help="Only export coverage snapshots without per-vehicle monthly history",
    )
    parser.add_argument(
        "--active-source",
        choices=["active", "groups"],
        default="active",
        help="Use active vehicles or all group candidates as the series fetch source",
    )
    parser.add_argument(
        "--output-dir",
        default=(
            "/Users/jiem/Documents/New project/Car Sales Data Anaylist/"
            "data/processed/ne_time_insurance_public"
        ),
        help="Output directory",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    ensure_dir(output_dir)

    session = build_session()
    groups_payload = fetch_groups(session, args.month)
    active_payload = fetch_vehicle_active_month(session, args.month)

    groups_obj = groups_payload.get("obj", {})
    active_obj = active_payload.get("obj", {})
    group_vehicle_rows = [
        {"model": item["key"], "snapshot_month": args.month, "source": "ne_time_insurance_groups"}
        for item in groups_obj.get("vehicle", [])
    ]
    active_vehicle_rows = [
        {
            "model": item["key"],
            "snapshot_month": args.month,
            "registration_volume": int(float(item["sum"])),
            "record_count": int(float(item.get("count", 0))),
            "source": "ne_time_insurance_preview",
        }
        for item in active_obj.get("sum", [])
    ]
    active_vehicle_rows.sort(
        key=lambda row: (-row["registration_volume"], -row["record_count"], row["model"])
    )

    write_csv(
        output_dir / "vehicle_groups_all.csv",
        group_vehicle_rows,
        ["model", "snapshot_month", "source"],
    )
    write_csv(
        output_dir / "vehicle_active_month.csv",
        active_vehicle_rows,
        ["model", "snapshot_month", "registration_volume", "record_count", "source"],
    )

    if args.active_source == "groups":
        selected_active_models = [row["model"] for row in group_vehicle_rows]
    else:
        selected_active_models = [row["model"] for row in active_vehicle_rows]
    if args.limit is not None:
        selected_active_models = selected_active_models[: args.limit]

    series_path = output_dir / "vehicle_monthly_series.csv"
    coverage_path = output_dir / "vehicle_monthly_series_coverage.csv"
    error_path = output_dir / "series_errors.csv"
    progress_path = output_dir / "progress.json"

    series_model_success_count = 0
    series_model_error_count = 0
    series_row_count = 0
    if not args.skip_series:
        series_model_success_count, series_model_error_count, series_row_count = run_series_fetch_incremental(
            selected_active_models,
            begin=args.begin,
            end=args.end,
            workers=args.workers,
            batch_size=args.batch_size,
            sleep_seconds=args.sleep_seconds,
            coverage_path=coverage_path,
            series_path=series_path,
            error_path=error_path,
            progress_path=progress_path,
        )
    elif progress_path.exists():
        progress_path.unlink()

    summary = {
        "snapshot_month": args.month,
        "series_begin": args.begin,
        "series_end": args.end,
        "series_source": args.active_source,
        "group_vehicle_count": len(group_vehicle_rows),
        "active_vehicle_count": len(active_vehicle_rows),
        "selected_active_vehicle_count": len(selected_active_models),
        "brand_count": len(groups_obj.get("brand", [])),
        "oem_count": len(groups_obj.get("oem_abbreviation", [])),
        "city_count": len(groups_obj.get("city", [])),
        "engine_volume_count": len(groups_obj.get("engine_volume", [])),
        "transmission_count": len(groups_obj.get("transmission", [])),
        "series_model_success_count": series_model_success_count,
        "series_model_error_count": series_model_error_count,
        "series_row_count": series_row_count,
        "batch_size": args.batch_size,
        "workers": args.workers,
        "sleep_seconds": args.sleep_seconds,
        "top10_models_current_month": active_vehicle_rows[:10],
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "groups_snapshot.json").write_text(
        json.dumps(groups_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "active_preview_snapshot.json").write_text(
        json.dumps(active_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
