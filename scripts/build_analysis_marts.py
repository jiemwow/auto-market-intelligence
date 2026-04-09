#!/usr/bin/env python3
"""Build dashboard/report-ready marts from the dual metric fact table."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
INPUT_DIR = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric"
OUTPUT_DIR = PROJECT_ROOT / "data" / "marts" / "dual_metric"


def pct_change(current: float, previous: float) -> float | None:
    if previous in (0, None) or pd.isna(previous):
        return None
    return round((current - previous) / previous * 100, 2)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fact = pd.read_csv(INPUT_DIR / "dual_metric_monthly_fact.csv")

    fact["period_date"] = pd.to_datetime(fact["period"] + "-01")
    latest_registration_period = fact.loc[fact["registration_volume"] > 0, "period"].max()
    latest_sales_period = fact.loc[fact["sales_volume"] > 0, "period"].max()
    latest_dual_period = fact.loc[(fact["sales_volume"] > 0) & (fact["registration_volume"] > 0), "period"].max()

    previous_registration_period = fact.loc[
        (fact["period"] < latest_registration_period) & (fact["registration_volume"] > 0),
        "period",
    ].max()
    previous_sales_period = fact.loc[
        (fact["period"] < latest_sales_period) & (fact["sales_volume"] > 0),
        "period",
    ].max()
    previous_dual_period = fact.loc[
        (fact["period"] < latest_dual_period) & (fact["sales_volume"] > 0) & (fact["registration_volume"] > 0),
        "period",
    ].max()

    latest_dual = fact[(fact["period"] == latest_dual_period) & (fact["sales_volume"] > 0) & (fact["registration_volume"] > 0)].copy()

    monthly_overview = (
        fact.groupby("period", as_index=False)
        .agg(
            total_sales_volume=("sales_volume", "sum"),
            total_registration_volume=("registration_volume", "sum"),
            active_sales_models=("has_sales", "sum"),
            active_registration_models=("has_registration", "sum"),
            dual_models=("source_presence", lambda s: (s == "dual").sum()),
        )
        .sort_values("period")
        .reset_index(drop=True)
    )
    monthly_overview["sales_mom_pct"] = monthly_overview["total_sales_volume"].pct_change().mul(100).round(2)
    monthly_overview["registration_mom_pct"] = monthly_overview["total_registration_volume"].pct_change().mul(100).round(2)

    latest_registration_snapshot = fact[fact["period"] == latest_registration_period].copy()
    latest_sales_snapshot = fact[fact["period"] == latest_sales_period].copy()
    latest_model_snapshot = latest_registration_snapshot[
        [
            "canonical_model_name",
            "brand_name",
            "manufacturer_name",
            "sales_volume",
            "registration_volume",
            "source_presence",
            "mapping_method",
            "mapping_confidence",
        ]
    ].sort_values(["registration_volume", "sales_volume"], ascending=[False, False])
    latest_model_snapshot.to_csv(OUTPUT_DIR / "latest_model_snapshot.csv", index=False, encoding="utf-8-sig")

    latest_dual["gap_volume"] = latest_dual["sales_volume"] - latest_dual["registration_volume"]
    latest_dual["gap_pct_vs_registration"] = (
        latest_dual.apply(
            lambda row: round((row["gap_volume"] / row["registration_volume"]) * 100, 2)
            if row["registration_volume"] > 0
            else None,
            axis=1,
        )
    )
    dual_gap_latest = latest_dual.sort_values("gap_volume", ascending=False)[
        [
            "canonical_model_name",
            "brand_name",
            "manufacturer_name",
            "sales_volume",
            "registration_volume",
            "gap_volume",
            "gap_pct_vs_registration",
            "mapping_method",
            "mapping_confidence",
        ]
    ]

    brand_period = (
        fact.groupby(["period", "brand_name"], as_index=False)
        .agg(
            sales_volume=("sales_volume", "sum"),
            registration_volume=("registration_volume", "sum"),
            model_count=("canonical_model_name", "nunique"),
        )
        .fillna({"brand_name": "未映射品牌"})
    )
    brand_latest_registration = brand_period[brand_period["period"] == latest_registration_period].copy()
    brand_latest_registration["combined_metric"] = (
        brand_latest_registration["sales_volume"] + brand_latest_registration["registration_volume"]
    )
    brand_latest_registration = brand_latest_registration.sort_values("combined_metric", ascending=False)
    brand_latest_dual = brand_period[brand_period["period"] == latest_dual_period].copy()
    brand_latest_dual["combined_metric"] = brand_latest_dual["sales_volume"] + brand_latest_dual["registration_volume"]
    brand_latest_dual = brand_latest_dual.sort_values("combined_metric", ascending=False)

    manufacturer_period = (
        fact.groupby(["period", "manufacturer_name"], as_index=False)
        .agg(
            sales_volume=("sales_volume", "sum"),
            registration_volume=("registration_volume", "sum"),
            model_count=("canonical_model_name", "nunique"),
        )
        .fillna({"manufacturer_name": "未映射厂商"})
    )
    manufacturer_latest_registration = manufacturer_period[manufacturer_period["period"] == latest_registration_period].copy()
    manufacturer_latest_registration["combined_metric"] = (
        manufacturer_latest_registration["sales_volume"] + manufacturer_latest_registration["registration_volume"]
    )
    manufacturer_latest_registration = manufacturer_latest_registration.sort_values("combined_metric", ascending=False)
    manufacturer_latest_dual = manufacturer_period[manufacturer_period["period"] == latest_dual_period].copy()
    manufacturer_latest_dual["combined_metric"] = (
        manufacturer_latest_dual["sales_volume"] + manufacturer_latest_dual["registration_volume"]
    )
    manufacturer_latest_dual = manufacturer_latest_dual.sort_values("combined_metric", ascending=False)

    latest_summary = {
        "latest_sales_period": latest_sales_period,
        "latest_registration_period": latest_registration_period,
        "latest_dual_period": latest_dual_period,
        "previous_sales_period": previous_sales_period,
        "previous_registration_period": previous_registration_period,
        "previous_dual_period": previous_dual_period,
        "latest_sales_volume": int(latest_sales_snapshot["sales_volume"].sum()),
        "latest_registration_volume": int(latest_registration_snapshot["registration_volume"].sum()),
        "latest_dual_sales_volume": int(latest_dual["sales_volume"].sum()),
        "latest_dual_registration_volume": int(latest_dual["registration_volume"].sum()),
        "sales_mom_pct": pct_change(
            latest_sales_snapshot["sales_volume"].sum(),
            fact[fact["period"] == previous_sales_period]["sales_volume"].sum() if previous_sales_period else None,
        ),
        "registration_mom_pct": pct_change(
            latest_registration_snapshot["registration_volume"].sum(),
            fact[fact["period"] == previous_registration_period]["registration_volume"].sum()
            if previous_registration_period
            else None,
        ),
        "dual_sales_mom_pct": pct_change(
            latest_dual["sales_volume"].sum(),
            fact[fact["period"] == previous_dual_period]["sales_volume"].sum() if previous_dual_period else None,
        ),
        "dual_registration_mom_pct": pct_change(
            latest_dual["registration_volume"].sum(),
            fact[fact["period"] == previous_dual_period]["registration_volume"].sum()
            if previous_dual_period
            else None,
        ),
        "dual_model_count": int(latest_dual["canonical_model_name"].nunique()),
        "top10_models_by_registration": latest_model_snapshot.head(10).to_dict(orient="records"),
        "top10_brands_registration_month": brand_latest_registration.head(10).to_dict(orient="records"),
        "top10_brands_dual_month": brand_latest_dual.head(10).to_dict(orient="records"),
        "top10_manufacturers_registration_month": manufacturer_latest_registration.head(10).to_dict(orient="records"),
        "top10_manufacturers_dual_month": manufacturer_latest_dual.head(10).to_dict(orient="records"),
        "largest_positive_gaps": dual_gap_latest.head(20).to_dict(orient="records"),
        "largest_negative_gaps": dual_gap_latest.sort_values("gap_volume").head(20).to_dict(orient="records"),
    }

    monthly_overview.to_csv(OUTPUT_DIR / "monthly_overview.csv", index=False, encoding="utf-8-sig")
    dual_gap_latest.to_csv(OUTPUT_DIR / "dual_gap_latest.csv", index=False, encoding="utf-8-sig")
    brand_period.to_csv(OUTPUT_DIR / "brand_period.csv", index=False, encoding="utf-8-sig")
    brand_latest_registration.to_csv(OUTPUT_DIR / "brand_latest_registration.csv", index=False, encoding="utf-8-sig")
    brand_latest_dual.to_csv(OUTPUT_DIR / "brand_latest_dual.csv", index=False, encoding="utf-8-sig")
    manufacturer_period.to_csv(OUTPUT_DIR / "manufacturer_period.csv", index=False, encoding="utf-8-sig")
    manufacturer_latest_registration.to_csv(OUTPUT_DIR / "manufacturer_latest_registration.csv", index=False, encoding="utf-8-sig")
    manufacturer_latest_dual.to_csv(OUTPUT_DIR / "manufacturer_latest_dual.csv", index=False, encoding="utf-8-sig")
    (OUTPUT_DIR / "latest_summary.json").write_text(json.dumps(latest_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "latest_sales_period": latest_sales_period,
        "latest_registration_period": latest_registration_period,
        "latest_dual_period": latest_dual_period,
        "monthly_overview_rows": int(len(monthly_overview)),
        "latest_model_rows": int(len(latest_model_snapshot)),
        "brand_period_rows": int(len(brand_period)),
        "manufacturer_period_rows": int(len(manufacturer_period)),
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
