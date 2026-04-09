#!/usr/bin/env python3
"""Resumable batch scraper for icauto ranking, model detail, and monthly series."""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup


RANKING_URL = "https://www.icauto.com.cn/rank/rank_949.html"
BASE_URL = "https://www.icauto.com.cn"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_RETRIES = 3
MONTH_MAP = {
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
    "十一": 11,
    "十二": 12,
}


def fetch_html(url: str, timeout: int = 30) -> str:
    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=timeout, headers=HEADERS)
            response.raise_for_status()
            return response.text
        except Exception as exc:  # pragma: no cover - network behavior
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(1.0 * attempt)
    assert last_error is not None
    raise last_error


def extract_model_links(html: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    links: dict[str, str] = {}
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        text = " ".join(anchor.stripped_strings)
        if href.startswith("/rank/car_") and text:
            links.setdefault(text, urljoin(BASE_URL, href))
    return links


def parse_brand_and_price(info: str) -> tuple[str | None, str | None]:
    brand_match = re.search(r"品牌:([^，]+)", str(info))
    price_match = re.search(r"指导价:([^\s]+)", str(info))
    brand = brand_match.group(1).strip() if brand_match else None
    price = price_match.group(1).strip() if price_match else None
    return brand, price


def extract_detail_fields(html: str) -> dict[str, str | None]:
    soup = BeautifulSoup(html, "html.parser")
    text = " ".join(soup.stripped_strings)
    fields = {
        "latest_month_sales": None,
        "year_to_date_sales": None,
        "brand_country": None,
        "vehicle_type": None,
        "manufacturer": None,
        "retention_rate": None,
        "body_structure": None,
        "detail_page_title": soup.title.get_text(" ", strip=True) if soup.title else None,
    }
    patterns = {
        "latest_month_sales": r"最新月销量：\s*([0-9,]+)\s*辆",
        "year_to_date_sales": r"累计销量为([0-9,]+)辆",
        "brand_country": r"品牌国别：\s*([^\s]+)",
        "vehicle_type": r"类型：\s*([^\s]+)",
        "manufacturer": r"车厂：\s*([^\s]+)",
        "retention_rate": r"保值率：\s*([^\s]+)",
        "body_structure": r"车身结构：\s*([^\s]+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            fields[key] = match.group(1).strip()
    return fields


def extract_monthly_sales(html: str, model: str) -> list[dict[str, object]]:
    try:
        tables = pd.read_html(StringIO(html))
    except ValueError:
        return []
    if not tables:
        return []

    sales_table = tables[0]
    if "年月" not in sales_table.columns:
        return []

    monthly_rows: list[dict[str, object]] = []
    for _, row in sales_table.iterrows():
        year_match = re.search(r"(\d{4})", str(row["年月"]))
        if not year_match:
            continue
        year = int(year_match.group(1))
        for month_cn, month_num in MONTH_MAP.items():
            if month_cn not in sales_table.columns:
                continue
            raw_value = row[month_cn]
            if pd.isna(raw_value):
                continue
            value_text = str(raw_value).strip().replace(",", "")
            if not value_text or value_text.lower() == "nan":
                continue
            monthly_rows.append(
                {
                    "model": model,
                    "period": f"{year:04d}-{month_num:02d}",
                    "year": year,
                    "month": month_num,
                    "sales_volume": int(float(value_text)),
                }
            )
    return monthly_rows


def sanitize_filename(text: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff_-]+", "_", text)
    return cleaned.strip("_")[:80] or "unknown"


def save_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2))


def load_json(path: Path) -> object:
    return json.loads(path.read_text())


def process_model(row: dict[str, object], cache_dir: Path) -> dict[str, object]:
    rank = int(row["#"])
    model = str(row["车型"])
    detail_url = row.get("detail_url")
    if not detail_url:
        raise ValueError("missing detail_url")

    cache_path = cache_dir / f"{rank:03d}_{sanitize_filename(model)}.json"
    if cache_path.exists():
        return load_json(cache_path)

    detail_html = fetch_html(str(detail_url))
    detail = extract_detail_fields(detail_html)
    monthly_rows = extract_monthly_sales(detail_html, model)
    payload = {
        "rank": rank,
        "model": model,
        "brand": row.get("brand"),
        "guide_price": row.get("guide_price"),
        "month_sales": int(row["月销量"]),
        "year_to_date": int(row["年累计"]),
        "detail_url": detail_url,
        "detail_fields": detail,
        "monthly_rows": monthly_rows,
    }
    save_json(cache_path, payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--top-n", type=int, default=500)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "data" / "processed" / "icauto_full"),
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    cache_dir = output_dir / "cache"
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    ranking_html = fetch_html(RANKING_URL)
    ranking_df = pd.read_html(RANKING_URL)[0]
    links = extract_model_links(ranking_html)
    ranking_df["detail_url"] = ranking_df["车型"].map(links)
    ranking_df["brand"], ranking_df["guide_price"] = zip(
        *ranking_df["资料信息"].map(parse_brand_and_price)
    )
    ranking_df = ranking_df.head(args.top_n).copy()

    ranking_csv = output_dir / "ranking_snapshot.csv"
    ranking_df.to_csv(ranking_csv, index=False)

    lock = threading.Lock()
    results: list[dict[str, object]] = []
    failures: list[dict[str, object]] = []

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {
            executor.submit(process_model, row._asdict() if hasattr(row, "_asdict") else row.to_dict(), cache_dir): idx
            for idx, row in ranking_df.iterrows()
        }
        for counter, future in enumerate(as_completed(future_map), start=1):
            try:
                payload = future.result()
                with lock:
                    results.append(payload)
            except Exception as exc:  # pragma: no cover - network behavior
                idx = future_map[future]
                row = ranking_df.loc[idx]
                with lock:
                    failures.append(
                        {
                            "rank": int(row["#"]),
                            "model": str(row["车型"]),
                            "detail_url": row.get("detail_url"),
                            "error": str(exc),
                        }
                    )
            if counter % 25 == 0:
                print(f"completed {counter}/{len(future_map)}")

    results = sorted(results, key=lambda item: item["rank"])
    detail_rows = []
    monthly_rows = []
    for item in results:
        detail_rows.append(
            {
                "rank": item["rank"],
                "model": item["model"],
                "brand": item["brand"],
                "guide_price": item["guide_price"],
                "month_sales": item["month_sales"],
                "year_to_date": item["year_to_date"],
                "detail_url": item["detail_url"],
                **item["detail_fields"],
            }
        )
        monthly_rows.extend(item["monthly_rows"])

    detail_df = pd.DataFrame(detail_rows)
    monthly_df = pd.DataFrame(monthly_rows)
    if not monthly_df.empty:
        monthly_df = monthly_df.sort_values(["model", "period"]).reset_index(drop=True)

    detail_json = output_dir / "detail_rows.json"
    detail_csv = output_dir / "detail_rows.csv"
    monthly_csv = output_dir / "monthly_long.csv"
    failures_json = output_dir / "failures.json"
    summary_json = output_dir / "summary.json"

    save_json(detail_json, detail_rows)
    detail_df.to_csv(detail_csv, index=False)
    monthly_df.to_csv(monthly_csv, index=False)
    save_json(failures_json, failures)

    monthly_summary = {}
    if not monthly_df.empty:
        by_model = (
            monthly_df.groupby("model")
            .agg(rows=("period", "count"), min_period=("period", "min"), max_period=("period", "max"))
            .reset_index()
        )
        monthly_summary = {
            "model_count_with_monthly_series": int(by_model["model"].nunique()),
            "min_period": str(monthly_df["period"].min()),
            "max_period": str(monthly_df["period"].max()),
            "rows_per_model_min": int(by_model["rows"].min()),
            "rows_per_model_max": int(by_model["rows"].max()),
        }

    summary = {
        "source": "icauto",
        "ranking_url": RANKING_URL,
        "requested_top_n": args.top_n,
        "workers": args.workers,
        "ranking_row_count": int(len(ranking_df)),
        "detail_success_count": len(detail_rows),
        "failure_count": len(failures),
        "monthly_row_count": int(len(monthly_df)),
        "monthly_summary": monthly_summary,
        "outputs": {
            "ranking_csv": str(ranking_csv),
            "detail_json": str(detail_json),
            "detail_csv": str(detail_csv),
            "monthly_csv": str(monthly_csv),
            "failures_json": str(failures_json),
            "cache_dir": str(cache_dir),
        },
    }
    save_json(summary_json, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
