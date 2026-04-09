#!/usr/bin/env python3
"""Standardize processed icauto outputs into model and monthly fact tables."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input-dir",
        default=str(Path(__file__).resolve().parents[1] / "data" / "processed" / "icauto_top500_full"),
    )
    parser.add_argument(
        "--output-dir",
        default=str(
            Path(__file__).resolve().parents[1] / "data" / "processed" / "icauto_top500_standardized"
        ),
    )
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    detail_df = pd.read_csv(input_dir / "detail_rows.csv")
    monthly_df = pd.read_csv(input_dir / "monthly_long.csv")

    detail_df = detail_df.rename(
        columns={
            "model": "model_name",
            "brand": "brand_name",
            "guide_price": "guide_price_text",
            "vehicle_type": "vehicle_type_text",
            "manufacturer": "manufacturer_name",
            "body_structure": "body_structure_text",
            "brand_country": "brand_country_text",
            "retention_rate": "retention_rate_text",
        }
    )
    detail_df["source_name"] = "车主手册"
    detail_df["source_type"] = "media_aggregator"
    detail_df["metric_type"] = "sales_volume"

    model_dim = detail_df[
        [
            "rank",
            "model_name",
            "brand_name",
            "manufacturer_name",
            "brand_country_text",
            "vehicle_type_text",
            "body_structure_text",
            "guide_price_text",
            "retention_rate_text",
            "detail_url",
            "detail_page_title",
            "source_name",
            "source_type",
        ]
    ].copy()

    monthly_df = monthly_df.rename(columns={"model": "model_name"})
    sales_fact = monthly_df.merge(
        model_dim[["rank", "model_name", "brand_name", "manufacturer_name", "detail_url"]],
        on="model_name",
        how="left",
    )
    sales_fact["metric_type"] = "sales_volume"
    sales_fact["source_name"] = "车主手册"
    sales_fact["source_type"] = "media_aggregator"
    sales_fact["unit"] = "辆"

    model_dim_csv = output_dir / "model_dimension.csv"
    sales_fact_csv = output_dir / "sales_monthly_fact.csv"
    summary_json = output_dir / "summary.json"

    model_dim.to_csv(model_dim_csv, index=False)
    sales_fact.to_csv(sales_fact_csv, index=False)

    summary = {
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "model_count": int(model_dim["model_name"].nunique()),
        "monthly_row_count": int(len(sales_fact)),
        "min_period": str(sales_fact["period"].min()),
        "max_period": str(sales_fact["period"].max()),
        "brand_count": int(sales_fact["brand_name"].nunique()),
        "manufacturer_count": int(sales_fact["manufacturer_name"].nunique()),
        "outputs": {
            "model_dimension_csv": str(model_dim_csv),
            "sales_monthly_fact_csv": str(sales_fact_csv),
        },
    }
    summary_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
