from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTEGRATED_DIR = PROJECT_ROOT / "data" / "processed" / "integrated_dual_metric"
WORKBENCH_DIR = PROJECT_ROOT / "data" / "marts" / "workbench"
DUAL_MART_DIR = PROJECT_ROOT / "data" / "marts" / "dual_metric"
ENRICHMENT_DIR = PROJECT_ROOT / "data" / "processed" / "enrichment_queues"
REPORT_PATH = PROJECT_ROOT / "docs" / "reports" / "2026-04-06-market-insight-brief.md"

PRICE_BANDS = [
    (0, 10, "0-10万"),
    (10, 20, "10-20万"),
    (20, 30, "20-30万"),
    (30, 40, "30-40万"),
    (40, 60, "40-60万"),
    (60, 999, "60万以上"),
]

PURE_EV_KEYWORDS = [
    "EV",
    "E-QM5",
    "E_TRON",
    "ETR0N",
    "IONIQ",
    "MODEL",
    "AION",
    "MONA",
    "蔚来",
    "小鹏",
    "极狐",
    "QQ冰淇淋",
    "小蚂蚁",
    "海鸥",
    "海豚",
    "元UP",
    "缤果",
    "奔腾小马",
    "纳米",
    "知豆",
    "极氪",
    "阿维塔",
    "iCAR",
    "SMART精灵",
]

HYBRID_KEYWORDS = [
    "DM-I",
    "DMI",
    "DM",
    "PHEV",
    "C-DM",
    "CDM",
    "EM-P",
    "EMI",
    "增程",
    "超级混动",
    "雷神",
    "HI4",
    "插混",
]


def load_json(path: Path, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not path.exists():
        return default.copy() if default else {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default.copy() if default else {}


def read_text(path: Path, default: str = "") -> str:
    if not path.exists():
        return default
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return default


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def parse_price_range(text: Optional[object]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    if text is None or pd.isna(text):
        return None, None, None
    raw = str(text).strip()
    if not raw or raw in {"nan", "万", "0.00万"}:
        return None, None, None
    values = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", raw)]
    if not values:
        return None, None, None
    if len(values) == 1:
        low = high = values[0]
    else:
        low, high = min(values), max(values)
    return low, high, round((low + high) / 2, 2)


def price_band_from_mid(price_mid: Optional[float]) -> str:
    if price_mid is None or pd.isna(price_mid):
        return "待补充"
    for low, high, label in PRICE_BANDS:
        if low <= price_mid < high:
            return label
    return "待补充"


def parse_percentage(text: Optional[object]) -> Optional[float]:
    if text is None or pd.isna(text):
        return None
    raw = str(text).strip().replace("%", "")
    if not raw or raw == "nan":
        return None
    try:
        return round(float(raw), 2)
    except ValueError:
        return None


def normalize_body_structure(text: Optional[str]) -> str:
    if text is None or pd.isna(text):
        return "待补充"
    first = str(text).split(",")[0].strip()
    if not first or first == "未知":
        return "待补充"
    if first in {"三厢车", "两厢车", "掀背车"}:
        return "轿车"
    return first


def extract_vehicle_size(text: Optional[str]) -> str:
    if text is None or pd.isna(text):
        return "待补充"
    raw = str(text).strip()
    for prefix in ["微型", "小型", "紧凑型", "中型", "中大型", "大型"]:
        if raw.startswith(prefix):
            return prefix
    return "待补充"


def extract_vehicle_form(text: Optional[str]) -> str:
    if text is None or pd.isna(text):
        return "待补充"
    raw = str(text).strip()
    for suffix in ["SUV", "轿车", "MPV", "旅行车", "客车"]:
        if suffix in raw:
            return suffix
    return "待补充"


def infer_energy_type(name: Optional[str], vehicle_type: Optional[str]) -> str:
    raw = f"{name or ''} {vehicle_type or ''}".upper().replace(" ", "")
    if any(keyword in raw for keyword in HYBRID_KEYWORDS):
        return "插混/增程"
    if any(keyword in raw for keyword in PURE_EV_KEYWORDS):
        return "纯电"
    if "新能源" in raw:
        return "新能源"
    return "燃油/未知"


def build_enriched_model_master(model_master: pd.DataFrame) -> pd.DataFrame:
    enriched = model_master.copy()
    price_triplets = enriched["guide_price_text"].apply(parse_price_range)
    enriched["price_min_wan"] = price_triplets.apply(lambda item: item[0])
    enriched["price_max_wan"] = price_triplets.apply(lambda item: item[1])
    enriched["price_mid_wan"] = price_triplets.apply(lambda item: item[2])
    enriched["price_band"] = enriched["price_mid_wan"].apply(price_band_from_mid)
    enriched["retention_rate_pct"] = enriched["retention_rate_text"].apply(parse_percentage)
    enriched["body_major"] = enriched["body_structure_text"].apply(normalize_body_structure)
    enriched["vehicle_size_class"] = enriched["vehicle_type_text"].apply(extract_vehicle_size)
    enriched["vehicle_form"] = enriched["vehicle_type_text"].apply(extract_vehicle_form)
    enriched["energy_type_guess"] = enriched.apply(
        lambda row: infer_energy_type(row["canonical_model_name"], row["vehicle_type_text"]),
        axis=1,
    )
    enriched["brand_name_display"] = enriched["brand_name"].fillna("待补充品牌")
    enriched["manufacturer_name_display"] = enriched["manufacturer_name"].fillna("待补充厂商")
    enriched["metadata_status"] = enriched.apply(
        lambda row: "待补维"
        if pd.isna(row["brand_name"]) or pd.isna(row["manufacturer_name"]) or pd.isna(row["vehicle_type_text"])
        else "已补齐",
        axis=1,
    )
    return enriched


def build_enriched_fact(fact: pd.DataFrame, enriched_master: pd.DataFrame) -> pd.DataFrame:
    model_columns = [
        "canonical_model_name",
        "price_min_wan",
        "price_max_wan",
        "price_mid_wan",
        "price_band",
        "retention_rate_pct",
        "body_major",
        "vehicle_size_class",
        "vehicle_form",
        "energy_type_guess",
        "brand_name_display",
        "manufacturer_name_display",
        "metadata_status",
        "has_icauto",
        "has_ne",
    ]
    merged = fact.copy()
    merged["period_date"] = pd.to_datetime(merged["period"] + "-01")
    merged = merged.merge(enriched_master[model_columns], on="canonical_model_name", how="left")
    merged["brand_name_display"] = merged["brand_name_display"].fillna(merged["brand_name"].fillna("待补充品牌"))
    merged["manufacturer_name_display"] = merged["manufacturer_name_display"].fillna(
        merged["manufacturer_name"].fillna("待补充厂商")
    )
    merged["body_major"] = merged["body_major"].fillna(merged["body_structure_text"].apply(normalize_body_structure))
    merged["vehicle_size_class"] = merged["vehicle_size_class"].fillna(
        merged["vehicle_type_text"].apply(extract_vehicle_size)
    )
    merged["vehicle_form"] = merged["vehicle_form"].fillna(merged["vehicle_type_text"].apply(extract_vehicle_form))
    merged["energy_type_guess"] = merged["energy_type_guess"].fillna(
        merged.apply(lambda row: infer_energy_type(row["canonical_model_name"], row["vehicle_type_text"]), axis=1)
    )
    return merged


def normalize_bundle_tables(model_master: pd.DataFrame, fact: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    normalized_master = model_master.copy()
    normalized_fact = fact.copy()
    if "period_date" not in normalized_fact.columns and "period" in normalized_fact.columns:
        normalized_fact["period_date"] = pd.to_datetime(normalized_fact["period"].astype(str) + "-01", errors="coerce")
    elif "period_date" in normalized_fact.columns:
        normalized_fact["period_date"] = pd.to_datetime(normalized_fact["period_date"], errors="coerce")
    return normalized_master, normalized_fact


def default_dual_summary(model_master: pd.DataFrame) -> Dict[str, Any]:
    return {
        "icauto_model_count": int(model_master["has_icauto"].fillna(False).sum()) if "has_icauto" in model_master.columns else 0,
        "ne_active_model_count": int(model_master["has_ne"].fillna(False).sum()) if "has_ne" in model_master.columns else 0,
        "dual_metric_model_count": int(model_master["canonical_model_name"].nunique())
        if "canonical_model_name" in model_master.columns
        else 0,
    }


def default_latest_summary(fact: pd.DataFrame) -> Dict[str, Any]:
    sales_periods = fact.loc[fact.get("sales_volume", pd.Series(dtype=float)).fillna(0) > 0, "period"] if "period" in fact.columns else pd.Series(dtype=str)
    registration_periods = (
        fact.loc[fact.get("registration_volume", pd.Series(dtype=float)).fillna(0) > 0, "period"]
        if "period" in fact.columns
        else pd.Series(dtype=str)
    )
    latest_sales_period = sales_periods.max() if not sales_periods.empty else "--"
    latest_registration_period = registration_periods.max() if not registration_periods.empty else "--"
    latest_dual_period = latest_registration_period if latest_registration_period != "--" else latest_sales_period
    dual_models = fact.loc[
        fact.get("sales_volume", pd.Series(dtype=float)).fillna(0).gt(0)
        & fact.get("registration_volume", pd.Series(dtype=float)).fillna(0).gt(0),
        "canonical_model_name",
    ] if "canonical_model_name" in fact.columns else pd.Series(dtype=str)
    return {
        "latest_sales_period": latest_sales_period,
        "latest_registration_period": latest_registration_period,
        "latest_dual_period": latest_dual_period,
        "sales_mom_pct": None,
        "registration_mom_pct": None,
        "dual_model_count": int(dual_models.nunique()) if not dual_models.empty else 0,
    }


def default_queue_summary() -> Dict[str, Any]:
    return {"queue_model_count": 0, "p0_count": 0, "p1_count": 0}


def default_mapping_review_summary() -> Dict[str, Any]:
    return {"high_risk_count": 0, "fuzzy_count": 0, "stripped_exact_count": 0}


def bundle_dependency_paths() -> Tuple[Path, ...]:
    return (
        WORKBENCH_DIR / "model_master_enriched.csv",
        WORKBENCH_DIR / "monthly_fact_enriched.csv",
        WORKBENCH_DIR / "summary.json",
        INTEGRATED_DIR / "summary.json",
        DUAL_MART_DIR / "latest_summary.json",
        DUAL_MART_DIR / "monthly_overview.csv",
        DUAL_MART_DIR / "latest_model_snapshot.csv",
        DUAL_MART_DIR / "brand_latest_dual.csv",
        DUAL_MART_DIR / "brand_latest_registration.csv",
        DUAL_MART_DIR / "manufacturer_latest_dual.csv",
        DUAL_MART_DIR / "dual_gap_latest.csv",
        INTEGRATED_DIR / "mapping_review" / "summary.json",
        ENRICHMENT_DIR / "registration_only_priority_enrichment_summary.json",
        ENRICHMENT_DIR / "registration_only_priority_enrichment.csv",
        REPORT_PATH,
    )


def get_bundle_signature() -> Tuple[Tuple[str, bool, int], ...]:
    signature = []
    for path in bundle_dependency_paths():
        exists = path.exists()
        mtime_ns = path.stat().st_mtime_ns if exists else 0
        signature.append((str(path.relative_to(PROJECT_ROOT)), exists, mtime_ns))
    return tuple(signature)


def load_base_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    model_master = pd.read_csv(INTEGRATED_DIR / "model_master.csv")
    fact = pd.read_csv(INTEGRATED_DIR / "dual_metric_monthly_fact.csv")
    return model_master, fact


def build_workbench_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    model_master, fact = load_base_tables()
    enriched_master = build_enriched_model_master(model_master)
    enriched_fact = build_enriched_fact(fact, enriched_master)
    return enriched_master, enriched_fact


def write_workbench_marts() -> Dict[str, Any]:
    WORKBENCH_DIR.mkdir(parents=True, exist_ok=True)
    enriched_master, enriched_fact = build_workbench_tables()
    enriched_master.to_csv(WORKBENCH_DIR / "model_master_enriched.csv", index=False, encoding="utf-8-sig")
    enriched_fact.to_csv(WORKBENCH_DIR / "monthly_fact_enriched.csv", index=False, encoding="utf-8-sig")

    summary = {
        "model_count": int(enriched_master["canonical_model_name"].nunique()),
        "fact_rows": int(len(enriched_fact)),
        "price_ready_models": int(enriched_master["price_mid_wan"].notna().sum()),
        "retention_ready_models": int(enriched_master["retention_rate_pct"].notna().sum()),
        "metadata_complete_models": int((enriched_master["metadata_status"] == "已补齐").sum()),
        "metadata_pending_models": int((enriched_master["metadata_status"] == "待补维").sum()),
        "energy_guess_counts": enriched_master["energy_type_guess"].value_counts(dropna=False).to_dict(),
    }
    (WORKBENCH_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return summary


def load_workbench_bundle() -> Dict[str, Any]:
    master_path = WORKBENCH_DIR / "model_master_enriched.csv"
    fact_path = WORKBENCH_DIR / "monthly_fact_enriched.csv"

    if master_path.exists() and fact_path.exists():
        enriched_master = read_csv(master_path)
        enriched_fact = read_csv(fact_path)
        workbench_summary = load_json(
            WORKBENCH_DIR / "summary.json",
            {
                "model_count": int(enriched_master["canonical_model_name"].nunique())
                if "canonical_model_name" in enriched_master.columns
                else 0,
                "fact_rows": int(len(enriched_fact)),
                "price_ready_models": int(enriched_master.get("price_mid_wan", pd.Series(dtype=float)).notna().sum()),
                "retention_ready_models": int(
                    enriched_master.get("retention_rate_pct", pd.Series(dtype=float)).notna().sum()
                ),
                "metadata_complete_models": int(
                    enriched_master.get("metadata_status", pd.Series(dtype=str)).eq("已补齐").sum()
                ),
                "metadata_pending_models": int(
                    enriched_master.get("metadata_status", pd.Series(dtype=str)).eq("待补维").sum()
                ),
                "energy_guess_counts": {},
            },
        )
    else:
        enriched_master, enriched_fact = build_workbench_tables()
        workbench_summary = {
            "model_count": int(enriched_master["canonical_model_name"].nunique()),
            "fact_rows": int(len(enriched_fact)),
            "price_ready_models": int(enriched_master["price_mid_wan"].notna().sum()),
            "retention_ready_models": int(enriched_master["retention_rate_pct"].notna().sum()),
            "metadata_complete_models": int((enriched_master["metadata_status"] == "已补齐").sum()),
            "metadata_pending_models": int((enriched_master["metadata_status"] == "待补维").sum()),
            "energy_guess_counts": enriched_master["energy_type_guess"].value_counts(dropna=False).to_dict(),
        }
    enriched_master, enriched_fact = normalize_bundle_tables(enriched_master, enriched_fact)

    return {
        "model_master": enriched_master,
        "fact": enriched_fact,
        "dual_summary": load_json(INTEGRATED_DIR / "summary.json", default_dual_summary(enriched_master)),
        "latest_summary": load_json(DUAL_MART_DIR / "latest_summary.json", default_latest_summary(enriched_fact)),
        "queue_summary": load_json(
            ENRICHMENT_DIR / "registration_only_priority_enrichment_summary.json",
            default_queue_summary(),
        ),
        "workbench_summary": workbench_summary,
        "monthly_overview": read_csv(DUAL_MART_DIR / "monthly_overview.csv"),
        "latest_model_snapshot": read_csv(DUAL_MART_DIR / "latest_model_snapshot.csv"),
        "brand_latest_dual": read_csv(DUAL_MART_DIR / "brand_latest_dual.csv"),
        "brand_latest_registration": read_csv(DUAL_MART_DIR / "brand_latest_registration.csv"),
        "manufacturer_latest_dual": read_csv(DUAL_MART_DIR / "manufacturer_latest_dual.csv"),
        "dual_gap_latest": read_csv(DUAL_MART_DIR / "dual_gap_latest.csv"),
        "mapping_review_summary": load_json(
            INTEGRATED_DIR / "mapping_review" / "summary.json",
            default_mapping_review_summary(),
        ),
        "report_markdown": read_text(REPORT_PATH, "暂无自动洞察摘要。"),
        "enrichment_queue": read_csv(ENRICHMENT_DIR / "registration_only_priority_enrichment.csv"),
    }
