#!/usr/bin/env python3
"""Prototype scraper for icauto ranking and model detail pages."""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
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


def fetch_html(url: str) -> str:
    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=30, headers=HEADERS)
            response.raise_for_status()
            return response.text
        except Exception as exc:  # pragma: no cover - network behavior
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(1.2 * attempt)
    assert last_error is not None
    raise last_error


def extract_model_links(html: str) -> dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    model_links: dict[str, str] = {}
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        text = " ".join(anchor.stripped_strings)
        if href.startswith("/rank/car_") and text:
            model_links.setdefault(text, urljoin(BASE_URL, href))
    return model_links


def parse_brand_and_price(info: str) -> tuple[str | None, str | None]:
    brand_match = re.search(r"品牌:([^，]+)", info)
    price_match = re.search(r"指导价:([^\s]+)", info)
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
    """Convert the yearly month table into a long-form monthly series."""
    try:
        tables = pd.read_html(StringIO(html))
    except ValueError:
        return []
    if not tables:
        return []

    month_map = {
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
    monthly_rows: list[dict[str, object]] = []
    sales_table = tables[0]
    if "年月" not in sales_table.columns:
        return monthly_rows

    for _, row in sales_table.iterrows():
        year_text = str(row["年月"]).strip()
        year_match = re.search(r"(\d{4})", year_text)
        if not year_match:
            continue
        year = int(year_match.group(1))
        for month_cn, month_num in month_map.items():
            if month_cn not in sales_table.columns:
                continue
            raw_value = row[month_cn]
            if pd.isna(raw_value):
                continue
            value_text = str(raw_value).strip()
            if not value_text or value_text.lower() == "nan":
                continue
            monthly_rows.append(
                {
                    "model": model,
                    "period": f"{year:04d}-{month_num:02d}",
                    "year": year,
                    "month": month_num,
                    "sales_volume": int(float(value_text.replace(",", ""))),
                }
            )
    return monthly_rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--top-n", type=int, default=10, help="Number of top models to enrich.")
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "data" / "staging" / "icauto_prototype"),
        help="Directory for output artifacts.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ranking_html = fetch_html(RANKING_URL)
    ranking_df = pd.read_html(RANKING_URL)[0]
    model_links = extract_model_links(ranking_html)

    ranking_df["detail_url"] = ranking_df["车型"].map(model_links)
    ranking_df["brand"], ranking_df["guide_price"] = zip(
        *ranking_df["资料信息"].map(parse_brand_and_price)
    )

    top_rows = ranking_df.head(args.top_n).copy()
    detail_rows = []
    monthly_rows = []
    failures = []
    for _, row in top_rows.iterrows():
        detail_url = row["detail_url"]
        if not detail_url:
            failures.append({"model": row["车型"], "detail_url": None, "error": "missing_detail_url"})
            continue
        try:
            detail_html = fetch_html(detail_url)
            detail = extract_detail_fields(detail_html)
            monthly_rows.extend(extract_monthly_sales(detail_html, row["车型"]))
            detail_rows.append(
                {
                    "rank": int(row["#"]),
                    "model": row["车型"],
                    "brand": row["brand"],
                    "guide_price": row["guide_price"],
                    "month_sales": int(row["月销量"]),
                    "year_to_date": int(row["年累计"]),
                    "detail_url": detail_url,
                    **detail,
                }
            )
        except Exception as exc:  # pragma: no cover - network behavior
            failures.append({"model": row["车型"], "detail_url": detail_url, "error": str(exc)})

    ranking_csv = output_dir / "ranking_top500.csv"
    detail_json = output_dir / f"detail_top{args.top_n}.json"
    monthly_csv = output_dir / f"monthly_top{args.top_n}.csv"
    failures_json = output_dir / f"failures_top{args.top_n}.json"
    summary_json = output_dir / "summary.json"

    ranking_df.to_csv(ranking_csv, index=False, quoting=csv.QUOTE_MINIMAL)
    detail_json.write_text(json.dumps(detail_rows, ensure_ascii=False, indent=2))
    monthly_df = pd.DataFrame(monthly_rows)
    if not monthly_df.empty:
        monthly_df = monthly_df.sort_values(["model", "period"]).reset_index(drop=True)
    monthly_df.to_csv(monthly_csv, index=False, quoting=csv.QUOTE_MINIMAL)
    failures_json.write_text(json.dumps(failures, ensure_ascii=False, indent=2))

    monthly_summary = {}
    if not monthly_df.empty:
        by_model = (
            monthly_df.groupby("model")
            .agg(
                rows=("period", "count"),
                min_period=("period", "min"),
                max_period=("period", "max"),
            )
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
        "row_count": int(len(ranking_df)),
        "enriched_count": len(detail_rows),
        "monthly_row_count": len(monthly_rows),
        "failure_count": len(failures),
        "ranking_csv": str(ranking_csv),
        "detail_json": str(detail_json),
        "monthly_csv": str(monthly_csv),
        "failures_json": str(failures_json),
        "monthly_summary": monthly_summary,
    }
    summary_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
