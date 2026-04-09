#!/usr/bin/env python3
"""Generate a markdown market insight brief from dual-metric marts."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path("/Users/jiem/Documents/New project/Car Sales Data Anaylist")
MART_DIR = PROJECT_ROOT / "data" / "marts" / "dual_metric"
OUT_DIR = PROJECT_ROOT / "docs" / "reports"


def format_int(value: float | int) -> str:
    return f"{int(value):,}"


def display_text(value: object, fallback: str) -> str:
    if pd.isna(value) or value in ("", None):
        return fallback
    return str(value)


def pick_cols(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    return df.loc[:, cols].copy()


def top_lines(df: pd.DataFrame, label_col: str, value_cols: list[str], limit: int = 5) -> list[str]:
    lines = []
    for row in df.head(limit).itertuples():
        metrics = "，".join(f"{col} {format_int(getattr(row, col))}" for col in value_cols)
        lines.append(f"- {display_text(getattr(row, label_col), '未映射')}：{metrics}")
    return lines


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    latest_summary = json.loads((MART_DIR / "latest_summary.json").read_text(encoding="utf-8"))
    latest_model_snapshot = pd.read_csv(MART_DIR / "latest_model_snapshot.csv")
    dual_gap_latest = pd.read_csv(MART_DIR / "dual_gap_latest.csv")
    brand_latest_dual = pd.read_csv(MART_DIR / "brand_latest_dual.csv")
    brand_latest_registration = pd.read_csv(MART_DIR / "brand_latest_registration.csv")
    manufacturer_latest_dual = pd.read_csv(MART_DIR / "manufacturer_latest_dual.csv")
    monthly_overview = pd.read_csv(MART_DIR / "monthly_overview.csv")
    integrated_summary = json.loads(
        (
            PROJECT_ROOT
            / "data"
            / "processed"
            / "integrated_dual_metric"
            / "summary.json"
        ).read_text(encoding="utf-8")
    )
    candidate_summary = json.loads(
        (
            PROJECT_ROOT
            / "data"
            / "processed"
            / "ne_time_candidate_sample"
            / "summary_final.json"
        ).read_text(encoding="utf-8")
    )

    report_date = date.today().isoformat()
    report_path = OUT_DIR / f"{report_date}-market-insight-brief.md"

    strongest_positive_gap = pick_cols(
        dual_gap_latest.sort_values("gap_volume", ascending=False).head(10),
        ["canonical_model_name", "brand_name", "sales_volume", "registration_volume", "gap_volume"],
    )
    strongest_negative_gap = pick_cols(
        dual_gap_latest.sort_values("gap_volume", ascending=True).head(10),
        ["canonical_model_name", "brand_name", "sales_volume", "registration_volume", "gap_volume"],
    )
    reg_only_head = latest_model_snapshot[latest_model_snapshot["source_presence"] == "registration_only"].head(10)

    latest_sales_period = latest_summary["latest_sales_period"]
    latest_registration_period = latest_summary["latest_registration_period"]
    latest_dual_period = latest_summary["latest_dual_period"]

    lines = [
        "# 中国乘用车双口径市场洞察简报",
        "",
        f"日期：`{report_date}`",
        "",
        "## 1. 执行摘要",
        "",
        f"- 当前已经形成一套可用于分析的双口径数据底座，统一车型数 `916`，月度事实行数 `25,196`。",
        f"- 销量主来源为 `车主手册`，累计车型 `572`；上险量主来源为 `NE时代` 活跃车型层，累计车型 `752`。",
        f"- 当前双源映射中，高置信匹配 `400` 条（`exact + normalized_exact + stripped_exact`），低量模糊匹配 `8` 条，整体映射已足够支撑第一版分析看板与月报。",
        f"- 候选层抽样显示，`NE时代 groups` 非活跃候选车型历史命中率约 `{candidate_summary['history_share_pct']}%`，说明继续扩展有价值，但更适合作为覆盖率增强工程，而不是当前最高优先级。",
        "",
        "## 2. 核心规模与时点",
        "",
        f"- 最新销量月份：`{latest_sales_period}`，当月销量汇总 `{format_int(latest_summary['latest_sales_volume'])}`。",
        f"- 最新上险月份：`{latest_registration_period}`，当月上险量汇总 `{format_int(latest_summary['latest_registration_volume'])}`。",
        f"- 最新双口径重叠月份：`{latest_dual_period}`，重叠车型 `{format_int(latest_summary['dual_model_count'])}` 个，销量 `{format_int(latest_summary['latest_dual_sales_volume'])}`，上险量 `{format_int(latest_summary['latest_dual_registration_volume'])}`。",
        f"- 双口径重叠月份环比：销量 `{latest_summary['dual_sales_mom_pct']}%`，上险量 `{latest_summary['dual_registration_mom_pct']}%`。",
        "",
        "## 3. 品牌格局观察",
        "",
        f"- 在双口径重叠月份 `({latest_dual_period})`，头部品牌仍由比亚迪、大众、丰田、特斯拉主导，且比亚迪与大众显著领先。",
        *top_lines(brand_latest_dual, "brand_name", ["sales_volume", "registration_volume", "combined_metric"], limit=8),
        "",
        f"- 在最新上险月份 `({latest_registration_period})`，大众、丰田、吉利汽车、奇瑞、特斯拉位于第一梯队，说明合资品牌在上险口径中的存在感仍然很强。",
        *top_lines(brand_latest_registration, "brand_name", ["registration_volume"], limit=8),
        "",
        "## 4. 厂商与车型观察",
        "",
        f"- 双口径重叠月份下，头部厂商以比亚迪、特斯拉中国、上汽大众、一汽-大众、吉利汽车为核心。",
        *top_lines(manufacturer_latest_dual, "manufacturer_name", ["sales_volume", "registration_volume", "combined_metric"], limit=8),
        "",
        f"- 最新上险车型排名显示，`{latest_registration_period}` 的高热车型以 Model Y、轩逸、朗逸、帕萨特、速腾等为代表；同时也出现小米YU7、理想i6、博越L 等目前仅出现在上险侧的新车型或未映射车型。",
        *top_lines(reg_only_head, "canonical_model_name", ["registration_volume"], limit=6),
        "",
        "## 5. 双口径差异观察",
        "",
        "- 销量显著高于上险量的车型，通常值得优先检查渠道压库、终端交付节奏或映射差异。",
        *[
            f"- {row.canonical_model_name}（{display_text(row.brand_name, '未映射品牌')}）：销量 {format_int(row.sales_volume)}，上险量 {format_int(row.registration_volume)}，差值 {format_int(row.gap_volume)}"
            for row in strongest_positive_gap.head(8).itertuples()
        ],
        "",
        "- 上险量显著高于销量的车型，更适合作为重点复核对象，可能涉及来源口径差异、车型代际混合、或销量抓取覆盖不足。",
        *[
            f"- {row.canonical_model_name}（{display_text(row.brand_name, '未映射品牌')}）：销量 {format_int(row.sales_volume)}，上险量 {format_int(row.registration_volume)}，差值 {int(row.gap_volume):,}"
            for row in strongest_negative_gap.head(8).itertuples()
        ],
        "",
        "## 6. 候选层扩展结论",
        "",
        f"- 本轮对 `NE时代 groups` 非活跃候选车型抽样 `200` 个，最终成功返回 `{candidate_summary['final_success_count']}` 个，仍有 `{candidate_summary['final_error_count']}` 个未决错误。",
        f"- 其中有历史上险记录的车型 `{candidate_summary['has_history_count']}` 个，占样本 `{candidate_summary['history_share_pct']}%`；无历史或近乎无历史的车型 `{candidate_summary['zero_history_count']}` 个。",
        "- 说明 `1897` 候选层并非空壳，里面确实包含历史车型与低销量长尾，但命中率明显低于活跃车型层，不适合作为当前主线抓取任务。",
        "",
        "样本中较值得保留追踪的候选车型包括：",
        *[
            f"- {item['ne_candidate_model_name']}：{format_int(item['history_total_registration_volume'])}，覆盖 {item['first_history_period']} 至 {item['last_history_period']}"
            for item in candidate_summary["top_models_with_history"][:10]
        ],
        "",
        "## 7. 下一步建议",
        "",
        "- 先基于现有 `916` 车型双口径底表推进仪表盘与月报模板，而不是继续无限制扩抓长尾。",
        "- 优先复核 `fuzzy` 与高风险映射清单，降低车型混配风险。",
        "- 对 `registration_only` 的高热新车型建立专项补维表，补齐品牌、厂商、能源形式和上市时间。",
        "- 将 `NE时代 groups` 候选层拆成两段推进：先冲高价值候选，再做低价值历史长尾归档。",
        "",
        "## 8. 产物引用",
        "",
        "- `data/processed/integrated_dual_metric/dual_metric_monthly_fact.csv`",
        "- `data/processed/integrated_dual_metric/model_master.csv`",
        "- `data/marts/dual_metric/latest_summary.json`",
        "- `data/processed/ne_time_candidate_sample/summary_final.json`",
    ]

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(report_path)


if __name__ == "__main__":
    main()
