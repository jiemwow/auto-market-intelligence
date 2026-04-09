#!/usr/bin/env python3
"""Build model mapping and integrated sales/registration dataset."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROCESSED_DIR / "integrated_dual_metric"


def normalize_text(value: str) -> str:
    text = (value or "").strip().lower()
    text = text.replace("＋", "+").replace("（", "(").replace("）", ")")
    text = text.replace("·", "").replace("•", "").replace(" ", "")
    text = text.replace("-", "").replace("_", "").replace("/", "")
    text = text.replace("　", "")
    text = text.replace("aion", "埃安")
    text = text.replace("mg", "名爵")
    text = text.replace("miniaceman", "miniaceman")
    text = re.sub(r"[()（）\[\]【】,，.。:：'\"`]", "", text)
    return text


def drop_prefixes(model: str, prefixes: list[str]) -> str:
    current = (model or "").strip()
    changed = True
    while changed and current:
        changed = False
        for prefix in prefixes:
            prefix = (prefix or "").strip()
            if not prefix:
                continue
            if current.startswith(prefix) and len(current) > len(prefix):
                current = current[len(prefix) :].strip()
                changed = True
    return current or model


def is_plausible_fuzzy(left_norm: str, right_norm: str) -> bool:
    if not left_norm or not right_norm:
        return False
    if left_norm in right_norm or right_norm in left_norm:
        return True
    if len(left_norm) >= 2 and len(right_norm) >= 2 and left_norm[-2:] == right_norm[-2:]:
        return True
    if len(left_norm) >= 3 and len(right_norm) >= 3 and left_norm[:3] == right_norm[:3]:
        return True
    return False


def similarity(left: str, right: str) -> float:
    return SequenceMatcher(None, left, right).ratio()


@dataclass
class MatchResult:
    icauto_model_name: str
    ne_model_name: str | None
    canonical_model_name: str
    mapping_method: str
    mapping_confidence: float


def build_icauto_dimension() -> pd.DataFrame:
    top500 = pd.read_csv(PROCESSED_DIR / "icauto_top500_standardized" / "model_dimension.csv")
    long_tail = pd.read_csv(PROCESSED_DIR / "icauto_long_tail" / "detail_rows.csv")
    long_tail = long_tail.rename(
        columns={
            "model_name": "model_name",
            "manufacturer_name": "manufacturer_name",
            "brand_country_text": "brand_country_text",
            "vehicle_type_text": "vehicle_type_text",
            "body_structure_text": "body_structure_text",
            "retention_rate_text": "retention_rate_text",
            "detail_url": "detail_url",
            "detail_page_title": "detail_page_title",
        }
    )
    long_tail["rank"] = pd.NA
    long_tail["brand_name"] = long_tail["brand_country_text"].fillna("").str.replace("中国", "", regex=False)
    long_tail["guide_price_text"] = pd.NA
    long_tail["source_name"] = "车主手册"
    long_tail["source_type"] = "media_aggregator"
    common_cols = [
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
    combined = pd.concat([top500[common_cols], long_tail[common_cols]], ignore_index=True)
    combined = combined.drop_duplicates(subset=["model_name"], keep="first").reset_index(drop=True)
    return combined


def build_icauto_monthly() -> pd.DataFrame:
    top500 = pd.read_csv(PROCESSED_DIR / "icauto_top500_standardized" / "sales_monthly_fact.csv")
    long_tail = pd.read_csv(PROCESSED_DIR / "icauto_long_tail" / "monthly_long.csv")
    long_tail["rank"] = pd.NA
    long_tail["brand_name"] = pd.NA
    long_tail["manufacturer_name"] = pd.NA
    long_tail["detail_url"] = pd.NA
    long_tail["metric_type"] = "sales_volume"
    long_tail["source_name"] = "车主手册"
    long_tail["source_type"] = "media_aggregator"
    long_tail["unit"] = "辆"
    common_cols = [
        "model_name",
        "period",
        "year",
        "month",
        "sales_volume",
        "rank",
        "brand_name",
        "manufacturer_name",
        "detail_url",
        "metric_type",
        "source_name",
        "source_type",
        "unit",
    ]
    combined = pd.concat([top500[common_cols], long_tail[common_cols]], ignore_index=True)
    combined = (
        combined.sort_values(["model_name", "period"])
        .drop_duplicates(subset=["model_name", "period"], keep="first")
        .reset_index(drop=True)
    )
    return combined


def build_mapping(icauto_dim: pd.DataFrame, ne_models: list[str]) -> pd.DataFrame:
    ne_records = []
    for model in sorted(ne_models):
        ne_records.append(
            {
                "ne_model_name": model,
                "ne_norm": normalize_text(model),
            }
        )
    ne_df = pd.DataFrame(ne_records)
    used_ne: set[str] = set()
    results: list[MatchResult] = []

    prefix_columns = ["brand_name", "manufacturer_name"]
    icauto_dim = icauto_dim.copy()
    icauto_dim["stripped_model_name"] = icauto_dim.apply(
        lambda row: drop_prefixes(
            str(row["model_name"]),
            [str(row.get(column, "")) for column in prefix_columns],
        ),
        axis=1,
    )
    icauto_dim["norm_model_name"] = icauto_dim["model_name"].map(normalize_text)
    icauto_dim["norm_stripped_model_name"] = icauto_dim["stripped_model_name"].map(normalize_text)

    exact_index = {row.ne_model_name: row.ne_model_name for row in ne_df.itertuples()}
    norm_index: dict[str, list[str]] = {}
    for row in ne_df.itertuples():
        norm_index.setdefault(row.ne_norm, []).append(row.ne_model_name)

    def unique_candidate(candidates: list[str]) -> str | None:
        remaining = [candidate for candidate in candidates if candidate not in used_ne]
        if len(remaining) == 1:
            return remaining[0]
        return None

    # Pass 1: exact
    for row in icauto_dim.itertuples():
        if row.model_name in exact_index and row.model_name not in used_ne:
            used_ne.add(row.model_name)
            results.append(
                MatchResult(
                    icauto_model_name=row.model_name,
                    ne_model_name=row.model_name,
                    canonical_model_name=row.model_name,
                    mapping_method="exact",
                    mapping_confidence=1.0,
                )
            )

    matched_icauto = {result.icauto_model_name for result in results}

    # Pass 2: normalized / stripped exact
    for row in icauto_dim.itertuples():
        if row.model_name in matched_icauto:
            continue
        candidate = unique_candidate(norm_index.get(row.norm_model_name, []))
        method = "normalized_exact"
        confidence = 0.98
        if candidate is None:
            candidate = unique_candidate(norm_index.get(row.norm_stripped_model_name, []))
            method = "stripped_exact"
            confidence = 0.95
        if candidate is not None:
            used_ne.add(candidate)
            results.append(
                MatchResult(
                    icauto_model_name=row.model_name,
                    ne_model_name=candidate,
                    canonical_model_name=candidate,
                    mapping_method=method,
                    mapping_confidence=confidence,
                )
            )

    matched_icauto = {result.icauto_model_name for result in results}

    # Pass 3: fuzzy
    for row in icauto_dim.itertuples():
        if row.model_name in matched_icauto:
            continue
        left = row.norm_stripped_model_name
        best_model = None
        best_score = 0.0
        for ne_row in ne_df.itertuples():
            if ne_row.ne_model_name in used_ne:
                continue
            if not is_plausible_fuzzy(left, ne_row.ne_norm):
                continue
            score = similarity(left, ne_row.ne_norm)
            if score > best_score:
                best_score = score
                best_model = ne_row.ne_model_name
        if best_model and best_score >= 0.84:
            used_ne.add(best_model)
            results.append(
                MatchResult(
                    icauto_model_name=row.model_name,
                    ne_model_name=best_model,
                    canonical_model_name=best_model,
                    mapping_method="fuzzy",
                    mapping_confidence=round(best_score, 4),
                )
            )
        else:
            results.append(
                MatchResult(
                    icauto_model_name=row.model_name,
                    ne_model_name=None,
                    canonical_model_name=row.model_name,
                    mapping_method="icauto_only",
                    mapping_confidence=0.0,
                )
            )

    mapped_ne = {result.ne_model_name for result in results if result.ne_model_name}
    for model in sorted(ne_models):
        if model not in mapped_ne:
            results.append(
                MatchResult(
                    icauto_model_name=None,  # type: ignore[arg-type]
                    ne_model_name=model,
                    canonical_model_name=model,
                    mapping_method="ne_only",
                    mapping_confidence=0.0,
                )
            )

    mapping_df = pd.DataFrame(
        [
            {
                "canonical_model_name": result.canonical_model_name,
                "icauto_model_name": result.icauto_model_name,
                "ne_model_name": result.ne_model_name,
                "mapping_method": result.mapping_method,
                "mapping_confidence": result.mapping_confidence,
            }
            for result in results
        ]
    )
    return mapping_df


def build_model_master(
    mapping_df: pd.DataFrame,
    icauto_dim: pd.DataFrame,
    ne_cov: pd.DataFrame,
) -> pd.DataFrame:
    model_master = mapping_df.merge(icauto_dim, how="left", left_on="icauto_model_name", right_on="model_name")
    ne_cov_small = ne_cov.rename(
        columns={
            "model": "ne_model_name",
            "series_row_count": "ne_series_row_count",
            "first_period": "ne_first_period",
            "last_period": "ne_last_period",
            "total_registration_volume": "ne_total_registration_volume",
        }
    )
    model_master = model_master.merge(ne_cov_small, how="left", on="ne_model_name")
    model_master["has_icauto"] = model_master["icauto_model_name"].notna()
    model_master["has_ne"] = model_master["ne_model_name"].notna()
    keep_cols = [
        "canonical_model_name",
        "icauto_model_name",
        "ne_model_name",
        "mapping_method",
        "mapping_confidence",
        "has_icauto",
        "has_ne",
        "brand_name",
        "manufacturer_name",
        "brand_country_text",
        "vehicle_type_text",
        "body_structure_text",
        "guide_price_text",
        "retention_rate_text",
        "detail_url",
        "ne_series_row_count",
        "ne_first_period",
        "ne_last_period",
        "ne_total_registration_volume",
    ]
    return model_master[keep_cols].sort_values("canonical_model_name").reset_index(drop=True)


def build_dual_metric_fact(
    mapping_df: pd.DataFrame,
    icauto_monthly: pd.DataFrame,
    ne_series: pd.DataFrame,
    model_master: pd.DataFrame,
) -> pd.DataFrame:
    icauto_map = mapping_df[["icauto_model_name", "canonical_model_name", "mapping_method", "mapping_confidence"]].dropna(
        subset=["icauto_model_name"]
    )
    ne_map = mapping_df[["ne_model_name", "canonical_model_name", "mapping_method", "mapping_confidence"]].dropna(
        subset=["ne_model_name"]
    )
    icauto_fact = icauto_monthly.merge(
        icauto_map,
        how="left",
        left_on="model_name",
        right_on="icauto_model_name",
    )
    icauto_fact["canonical_model_name"] = icauto_fact["canonical_model_name"].fillna(icauto_fact["model_name"])
    icauto_fact = icauto_fact[
        [
            "canonical_model_name",
            "model_name",
            "period",
            "sales_volume",
            "brand_name",
            "manufacturer_name",
            "mapping_method",
            "mapping_confidence",
        ]
    ].rename(columns={"model_name": "icauto_model_name"})

    ne_fact = ne_series.merge(ne_map, how="left", left_on="model", right_on="ne_model_name")
    ne_fact["canonical_model_name"] = ne_fact["canonical_model_name"].fillna(ne_fact["model"])
    ne_fact = ne_fact[
        [
            "canonical_model_name",
            "model",
            "period",
            "registration_volume",
            "record_count",
            "mapping_method",
            "mapping_confidence",
        ]
    ].rename(columns={"model": "ne_model_name"})

    merged = icauto_fact.merge(
        ne_fact,
        how="outer",
        on=["canonical_model_name", "period"],
        suffixes=("_icauto", "_ne"),
    )
    merged = merged.merge(
        model_master[
            [
                "canonical_model_name",
                "icauto_model_name",
                "ne_model_name",
                "brand_name",
                "manufacturer_name",
                "vehicle_type_text",
                "body_structure_text",
                "guide_price_text",
                "mapping_method",
                "mapping_confidence",
            ]
        ].drop_duplicates("canonical_model_name"),
        how="left",
        on="canonical_model_name",
        suffixes=("", "_master"),
    )
    for field in ["brand_name", "manufacturer_name", "vehicle_type_text", "body_structure_text", "guide_price_text"]:
        master_field = f"{field}_master"
        if master_field in merged.columns:
            merged[field] = merged[field].fillna(merged[master_field])
    for field in ["mapping_method", "mapping_confidence"]:
        master_field = f"{field}_master"
        if master_field in merged.columns:
            merged[field] = merged[field].fillna(merged[master_field])
    for field in ["icauto_model_name", "ne_model_name"]:
        master_field = f"{field}_master"
        if master_field in merged.columns:
            merged[field] = merged[field].fillna(merged[master_field])
    merged["year"] = merged["period"].str.slice(0, 4).astype(int)
    merged["month"] = merged["period"].str.slice(5, 7).astype(int)
    merged["sales_volume"] = merged["sales_volume"].fillna(0).astype(int)
    merged["registration_volume"] = merged["registration_volume"].fillna(0).astype(int)
    merged["record_count"] = merged["record_count"].fillna(0).astype(int)
    merged["has_sales"] = merged["sales_volume"] > 0
    merged["has_registration"] = merged["registration_volume"] > 0
    merged["source_presence"] = merged.apply(
        lambda row: (
            "dual"
            if pd.notna(row.get("icauto_model_name")) and pd.notna(row.get("ne_model_name"))
            else "sales_only"
            if pd.notna(row.get("icauto_model_name"))
            else "registration_only"
        ),
        axis=1,
    )
    keep_cols = [
        "canonical_model_name",
        "period",
        "year",
        "month",
        "icauto_model_name",
        "ne_model_name",
        "brand_name",
        "manufacturer_name",
        "vehicle_type_text",
        "body_structure_text",
        "guide_price_text",
        "mapping_method",
        "mapping_confidence",
        "sales_volume",
        "registration_volume",
        "record_count",
        "has_sales",
        "has_registration",
        "source_presence",
    ]
    merged = merged[keep_cols].sort_values(["canonical_model_name", "period"]).reset_index(drop=True)
    return merged


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    icauto_dim = build_icauto_dimension()
    icauto_monthly = build_icauto_monthly()
    ne_cov = pd.read_csv(PROCESSED_DIR / "ne_time_insurance_public_all_active" / "vehicle_monthly_series_coverage.csv")
    ne_series = pd.read_csv(PROCESSED_DIR / "ne_time_insurance_public_all_active" / "vehicle_monthly_series.csv")

    mapping_df = build_mapping(icauto_dim, sorted(ne_cov["model"].dropna().astype(str).unique()))
    model_master = build_model_master(mapping_df, icauto_dim, ne_cov)
    dual_metric_fact = build_dual_metric_fact(mapping_df, icauto_monthly, ne_series, model_master)

    mapping_df.sort_values(
        ["mapping_method", "canonical_model_name"],
        ascending=[True, True],
    ).to_csv(OUTPUT_DIR / "model_name_mapping.csv", index=False, encoding="utf-8-sig")
    model_master.to_csv(OUTPUT_DIR / "model_master.csv", index=False, encoding="utf-8-sig")
    dual_metric_fact.to_csv(OUTPUT_DIR / "dual_metric_monthly_fact.csv", index=False, encoding="utf-8-sig")

    method_counts = mapping_df["mapping_method"].value_counts().to_dict()
    summary = {
        "icauto_model_count": int(icauto_dim["model_name"].nunique()),
        "ne_active_model_count": int(ne_cov["model"].nunique()),
        "mapping_method_counts": method_counts,
        "dual_metric_row_count": int(len(dual_metric_fact)),
        "dual_metric_model_count": int(dual_metric_fact["canonical_model_name"].nunique()),
        "dual_presence_counts": dual_metric_fact["source_presence"].value_counts().to_dict(),
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
