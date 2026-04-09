#!/usr/bin/env python3
"""Fetch long-tail icauto model pages that are outside the current Top500 snapshot."""

from __future__ import annotations

import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup


ROOT_URL = "https://www.icauto.com.cn/rank/"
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
        except Exception as exc:  # pragma: no cover
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(attempt)
    assert last_error is not None
    raise last_error


def extract_monthly_sales(html: str, model: str) -> list[dict[str, object]]:
    try:
        tables = pd.read_html(StringIO(html))
    except ValueError:
        return []
    if not tables or "年月" not in tables[0].columns:
        return []
    rows = []
    for _, row in tables[0].iterrows():
        m = re.search(r"(\d{4})", str(row["年月"]))
        if not m:
            continue
        year = int(m.group(1))
        for cn, month in MONTH_MAP.items():
            if cn not in tables[0].columns:
                continue
            value = row[cn]
            if pd.isna(value):
                continue
            value_text = str(value).strip().replace(",", "")
            if not value_text or value_text.lower() == "nan":
                continue
            rows.append(
                {
                    "model_name": model,
                    "period": f"{year:04d}-{month:02d}",
                    "year": year,
                    "month": month,
                    "sales_volume": int(float(value_text)),
                }
            )
    return rows


def extract_detail(url: str) -> dict[str, object]:
    html = fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    model_name = title.split("销量排行榜")[0].strip() if "销量排行榜" in title else title[:50]
    text = " ".join(soup.stripped_strings)
    def grab(pattern: str) -> str | None:
        m = re.search(pattern, text)
        return m.group(1).strip() if m else None
    return {
        "model_name": model_name,
        "detail_url": url,
        "detail_page_title": title,
        "latest_month_sales": grab(r"最新月销量：\s*([0-9,]+)\s*辆"),
        "year_to_date_sales": grab(r"累计销量为([0-9,]+)辆"),
        "brand_country_text": grab(r"品牌国别：\s*([^\s]+)"),
        "vehicle_type_text": grab(r"类型：\s*([^\s]+)"),
        "manufacturer_name": grab(r"车厂：\s*([^\s]+)"),
        "retention_rate_text": grab(r"保值率：\s*([^\s]+)"),
        "body_structure_text": grab(r"车身结构：\s*([^\s]+)"),
        "monthly_rows": extract_monthly_sales(html, model_name),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parents[1] / "data" / "processed" / "icauto_long_tail"),
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    root_html = fetch_html(ROOT_URL)
    root_links = sorted(set(re.findall(r"/rank/car_\d+\.html", root_html)))
    top500 = pd.read_csv(
        Path(__file__).resolve().parents[1] / "data" / "processed" / "icauto_top500_full" / "ranking_snapshot.csv"
    )
    existing = set(top500["detail_url"].dropna().str.replace(BASE_URL, "", regex=False))
    extras = [urljoin(BASE_URL, link) for link in root_links if link not in existing]

    details = []
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {executor.submit(extract_detail, url): url for url in extras}
        for future in as_completed(future_map):
            url = future_map[future]
            try:
                details.append(future.result())
            except Exception as exc:  # pragma: no cover
                failures.append({"detail_url": url, "error": str(exc)})

    details = sorted(details, key=lambda x: x["model_name"])
    detail_rows = [{k: v for k, v in item.items() if k != "monthly_rows"} for item in details]
    monthly_rows = []
    for item in details:
        monthly_rows.extend(item["monthly_rows"])

    pd.DataFrame(detail_rows).to_csv(output_dir / "detail_rows.csv", index=False)
    pd.DataFrame(monthly_rows).sort_values(["model_name", "period"]).to_csv(
        output_dir / "monthly_long.csv", index=False
    )
    (output_dir / "extra_urls.json").write_text(json.dumps(extras, ensure_ascii=False, indent=2))
    (output_dir / "failures.json").write_text(json.dumps(failures, ensure_ascii=False, indent=2))
    summary = {
        "root_visible_model_links": len(root_links),
        "top500_existing_links": len(existing),
        "extra_link_count": len(extras),
        "detail_success_count": len(detail_rows),
        "failure_count": len(failures),
        "monthly_row_count": len(monthly_rows),
        "outputs": {
            "detail_rows_csv": str(output_dir / "detail_rows.csv"),
            "monthly_long_csv": str(output_dir / "monthly_long.csv"),
            "failures_json": str(output_dir / "failures.json"),
            "extra_urls_json": str(output_dir / "extra_urls.json"),
        },
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
