from __future__ import annotations

import html
import io
import sys
from urllib.parse import quote
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ui.dashboard_data import get_bundle_signature, load_workbench_bundle
from src.ui.dashboard_theme import (
    inject_theme,
    render_context_stats,
    render_inspector_shell,
    render_surface_intro,
)


PAGES = ["分析工作台", "洞察首页", "车型档案", "报告中心", "数据健康"]
NAV_LABELS = {
    "分析工作台": "工作台",
    "洞察首页": "洞察",
    "车型档案": "档案",
    "报告中心": "报告",
    "数据健康": "健康",
}
NAV_LABEL_TO_PAGE = {label: page for page, label in NAV_LABELS.items()}
TOPBAR_NAV_ICONS = {
    "分析工作台": "dashboard",
    "洞察首页": "sparkles",
    "车型档案": "car",
    "报告中心": "article",
    "数据健康": "activity",
}
GRAIN_OPTIONS = {"车型": "canonical_model_name", "品牌": "brand_name_display", "厂商": "manufacturer_name_display"}
METRIC_OPTIONS = {
    "销量": "sales_volume",
    "上险量": "registration_volume",
    "双口径总量": "combined_metric",
    "双口径差值": "gap_volume",
}
NUMERIC_FIELDS = {
    "平均指导价": "avg_price_wan",
    "中位保值率": "avg_retention_pct",
    "销量": "sales_volume",
    "上险量": "registration_volume",
    "双口径总量": "combined_metric",
    "双口径差值": "gap_volume",
    "车型数": "model_count",
    "销量份额": "sales_share_pct",
    "上险份额": "registration_share_pct",
}
COLOR_FIELDS = {
    "车身形式": "body_major",
    "能源形式(启发式)": "energy_type_guess",
    "数据状态": "metadata_status",
    "来源覆盖": "source_presence_mode",
    "品牌": "brand_name_display",
}
RULE_FIELDS = {
    "brand_name_display": {"label": "品牌", "type": "categorical"},
    "manufacturer_name_display": {"label": "厂商", "type": "categorical"},
    "canonical_model_name": {"label": "车型", "type": "categorical"},
    "body_major": {"label": "车身形式", "type": "categorical"},
    "vehicle_size_class": {"label": "车型级别", "type": "categorical"},
    "vehicle_form": {"label": "车型类别", "type": "categorical"},
    "price_band": {"label": "价格带", "type": "categorical"},
    "price_mid_wan": {"label": "价格中位数(万)", "type": "numeric"},
    "retention_rate_pct": {"label": "保值率(%)", "type": "numeric"},
    "energy_type_guess": {"label": "能源形式(启发式)", "type": "categorical"},
    "source_presence": {"label": "来源覆盖", "type": "categorical"},
    "mapping_method": {"label": "映射方式", "type": "categorical"},
    "metadata_status": {"label": "补维状态", "type": "categorical"},
}

THEME_SEQUENCE = ["#7c66ff", "#5c8dff", "#33c2a3", "#f0a54b", "#8d96aa", "#ec6b7b"]
STATUS_COLORS = {
    "已补齐": "#7c66ff",
    "待补维": "#f0a54b",
    "dual": "#7c66ff",
    "sales_only": "#8d96aa",
    "registration_only": "#33c2a3",
}
PLOTLY_FONT_FAMILY = '"SF Pro Text", "SF Pro Display", "PingFang SC", "Helvetica Neue", Arial, sans-serif'
CHART_GRID = "rgba(255, 255, 255, 0.06)"
CHART_TEXT = "#9ea7ba"
CHART_TEXT_STRONG = "#edf2fb"
WORKBENCH_CONTROL_PREFIX = "wb_"
WORKBENCH_RESET_PREFIXES = ("wb_", "group_a_", "group_b_", "inspector_selector_", "profile_model_selector")


def fmt_int(value: Any) -> str:
    if value is None or pd.isna(value):
        return "--"
    return f"{int(round(float(value))):,}"


def fmt_wan(value: Any) -> str:
    if value is None or pd.isna(value):
        return "--"
    return f"{float(value):.1f}万"


def fmt_pct(value: Any) -> str:
    if value is None or pd.isna(value):
        return "--"
    return f"{float(value):+.1f}%"


def clean_markdown_excerpt(markdown_text: str, max_lines: int = 16) -> str:
    lines = [line.strip() for line in markdown_text.splitlines() if line.strip()]
    cleaned = [line.lstrip("# ").strip() for line in lines if not line.startswith("```")]
    return "\n".join(cleaned[:max_lines])


@st.cache_data(show_spinner=False)
def get_bundle(_signature: Tuple[Tuple[str, bool, int], ...]) -> Dict[str, Any]:
    return load_workbench_bundle()


def init_state() -> None:
    st.session_state.setdefault("saved_views", [])
    st.session_state.setdefault("report_sections", [])
    st.session_state.setdefault("nav_page", "分析工作台")
    st.session_state.setdefault("detail_model", "Model Y")


def safe_series_round(series: pd.Series, total: float) -> pd.Series:
    if total <= 0:
        return pd.Series(0.0, index=series.index)
    return ((series / total) * 100).round(2)


def summarize_category(values: pd.Series, fallback: str = "待补充", mixed: str = "多类型") -> str:
    cleaned = values.dropna().astype(str)
    cleaned = cleaned[cleaned.ne("") & cleaned.ne("nan")]
    if cleaned.empty:
        return fallback
    unique_values = pd.unique(cleaned)
    if len(unique_values) == 1:
        return str(unique_values[0])
    return mixed


def style_plotly_figure(fig: go.Figure, *, height: Optional[int] = None, show_x_grid: bool = False, show_y_grid: bool = False) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=8),
        font=dict(family=PLOTLY_FONT_FAMILY, color=CHART_TEXT),
        legend_title_text="",
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(color=CHART_TEXT, size=10),
        ),
        hoverlabel=dict(
            bgcolor="#181b23",
            bordercolor="#2c313d",
            font=dict(family=PLOTLY_FONT_FAMILY, color=CHART_TEXT_STRONG),
        ),
        height=height,
    )
    fig.update_xaxes(
        showgrid=show_x_grid,
        gridcolor=CHART_GRID,
        linecolor="rgba(255,255,255,0.05)",
        zeroline=False,
        color=CHART_TEXT,
        tickfont=dict(size=11),
        title_font=dict(size=10, color=CHART_TEXT),
    )
    fig.update_yaxes(
        showgrid=show_y_grid,
        gridcolor=CHART_GRID,
        linecolor="rgba(255,255,255,0.05)",
        zeroline=False,
        color=CHART_TEXT,
        tickfont=dict(size=11),
        title_font=dict(size=10, color=CHART_TEXT),
    )
    return fig


def clear_workbench_state() -> None:
    for key in list(st.session_state.keys()):
        if key.startswith(WORKBENCH_RESET_PREFIXES):
            del st.session_state[key]


def period_defaults(periods: List[str], latest_dual_period: str) -> Tuple[str, str]:
    if latest_dual_period not in periods:
        return periods[max(0, len(periods) - 12)], periods[-1]
    end_idx = periods.index(latest_dual_period)
    start_idx = max(0, end_idx - 11)
    return periods[start_idx], periods[end_idx]


def normalize_period_range(periods: List[str], start_period: str, end_period: str) -> Tuple[str, str]:
    start_idx = periods.index(start_period)
    end_idx = periods.index(end_period)
    if start_idx <= end_idx:
        return start_period, end_period
    return end_period, start_period


def render_global_banner(bundle: Dict[str, Any], controls: Dict[str, Any], filtered: pd.DataFrame, snapshot: pd.DataFrame) -> None:
    dual = bundle["dual_summary"]
    latest = bundle["latest_summary"]
    queue = bundle["queue_summary"]
    start_period, end_period = controls["period_range"]
    analysis_name = controls["template"] if controls["mode"] == "模板模式" else controls["chart_type"]
    source_scope = "双源覆盖" if not controls["source_families"] else " / ".join(controls["source_families"])
    subtitle = (
        f"{controls['grain']}视角 · {analysis_name} · 主指标 {controls['metric_focus']} · "
        f"{source_scope} · 统一车型池 {dual['dual_metric_model_count']} · 命中实体 {len(snapshot)}"
    )
    badges = [
        f"范围 {start_period} → {end_period}",
        f"车型池 {dual['dual_metric_model_count']}",
        f"上险最新 {latest['latest_registration_period']}",
        f"P0 待补维 {queue['p0_count']}",
    ]
    return None


def render_app_topbar(page: str, bundle: Dict[str, Any]) -> None:
    latest = bundle["latest_summary"]
    dual = bundle["dual_summary"]
    queue = bundle["queue_summary"]
    subtitle_map = {
        "分析工作台": "车型级双口径分析与自由配置工作区",
        "洞察首页": "管理层摘要、头部变化与市场洞察",
        "车型档案": "单车型趋势、属性与双口径表现",
        "报告中心": "工作台视图沉淀与报告草稿输出",
        "数据健康": "覆盖率、映射质量与补维优先级",
    }
    badge_sets = {
        "分析工作台": [
            f"统一车型 {dual['dual_metric_model_count']}",
            f"销量最新 {latest['latest_sales_period']}",
            f"上险最新 {latest['latest_registration_period']}",
            f"P0 待补维 {queue['p0_count']}",
        ],
        "洞察首页": [
            f"统一车型 {dual['dual_metric_model_count']}",
            f"最新双口径 {latest['latest_dual_period']}",
        ],
        "车型档案": [
            f"统一车型 {dual['dual_metric_model_count']}",
            f"上险最新 {latest['latest_registration_period']}",
        ],
        "报告中心": [
            f"统一车型 {dual['dual_metric_model_count']}",
            f"P0 待补维 {queue['p0_count']}",
        ],
        "数据健康": [
            f"统一车型 {dual['dual_metric_model_count']}",
            f"待补维 {queue['queue_model_count']}",
            f"P0 {queue['p0_count']}",
        ],
    }

    def svg_icon(name: str) -> str:
        icons = {
            "dashboard": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 2.5h4v4h-4zM9.5 2.5h4v4h-4zM2.5 9.5h4v4h-4zM9.5 9.5h4v4h-4z"/></svg>',
            "sparkles": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1l1.2 3.8L13 6l-3.8 1.2L8 11 6.8 7.2 3 6l3.8-1.2L8 1zm4.5 8.5.6 1.9 1.9.6-1.9.6-.6 1.9-.6-1.9-1.9-.6 1.9-.6.6-1.9zM3.2 9.2l.5 1.4 1.4.5-1.4.5-.5 1.4-.5-1.4-1.4-.5 1.4-.5.5-1.4z"/></svg>',
            "car": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4.5h8l1.5 3.5v3H12.4a1.4 1.4 0 01-2.8 0H6.4a1.4 1.4 0 01-2.8 0H2.5v-3L4 4.5zm1 .9L3.8 8.2h8.4L11 5.4H5z"/></svg>',
            "article": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2.5h10v11H3zM5 5h6v1H5zm0 2.2h6v1H5zm0 2.2h4v1H5z"/></svg>',
            "activity": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 9.2h2.3l1.4-3.6 2.1 5 1.8-3.2H14v1.2h-3.8L7.5 13 5.4 8l-.8 2.4H2z"/></svg>',
        }
        return icons[name]

    nav_markup = "".join(
        f'<a class="app-topbar-nav-item{" is-active" if option == page else ""}" href="?page={quote(option)}">'
        f'<span class="app-topbar-nav-icon">{svg_icon(TOPBAR_NAV_ICONS[option])}</span>'
        f'<span class="app-topbar-nav-label">{html.escape(NAV_LABELS[option])}</span>'
        f"</a>"
        for option in PAGES
    )
    badges_markup = "".join(f'<span class="app-topbar-badge">{html.escape(item)}</span>' for item in badge_sets[page])
    st.markdown(
        f"""
        <div class="app-topbar-shell">
            <div class="app-topbar-main">
                <div class="app-topbar-copy">
                    <div class="app-topbar-title">{html.escape(NAV_LABELS[page])}</div>
                    <div class="app-topbar-subtitle">{html.escape(subtitle_map[page])}</div>
                </div>
                <div class="app-topbar-nav">{nav_markup}</div>
                <div class="app-topbar-badges">{badges_markup}</div>
            </div>
            <div class="app-topbar-divider"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand(bundle: Dict[str, Any]) -> None:
    st.markdown(
        f"""
        <div class="sidebar-brand" title="Car Sales Analysis Terminal">
            <div class="sidebar-brand-badge">CS</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_console_section(title: str, copy: str = "") -> None:
    body = f'<div class="console-section-copy">{copy}</div>' if copy else ""
    st.markdown(
        f"""
        <div class="console-section">
            <div class="console-section-title">{title}</div>
            {body}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_non_workbench_sidebar(page: str, bundle: Dict[str, Any]) -> None:
    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)


def get_field_options(frame: pd.DataFrame, field: str) -> List[Any]:
    values = frame[field].dropna().astype(str).unique().tolist()
    return sorted(values)


def render_rule_group_ui(group_name: str, key_prefix: str, frame: pd.DataFrame) -> Dict[str, Any]:
    enabled = st.toggle(f"启用{group_name}", value=False, key=f"{key_prefix}_enabled")
    if not enabled:
        return {"enabled": False, "mode": "AND", "rules": []}

    mode = st.radio(
        f"{group_name}组内关系",
        options=["AND", "OR"],
        horizontal=True,
        key=f"{key_prefix}_mode",
    )
    rule_count = st.slider(
        f"{group_name}规则数",
        min_value=1,
        max_value=3,
        value=1,
        key=f"{key_prefix}_count",
    )
    rules: List[Dict[str, Any]] = []
    for index in range(rule_count):
        st.caption(f"{group_name} / 规则 {index + 1}")
        field = st.selectbox(
            "字段",
            options=list(RULE_FIELDS.keys()),
            format_func=lambda item: RULE_FIELDS[item]["label"],
            key=f"{key_prefix}_field_{index}",
        )
        field_meta = RULE_FIELDS[field]
        negate = st.toggle("排除", value=False, key=f"{key_prefix}_negate_{index}")

        if field_meta["type"] == "categorical":
            values = st.multiselect(
                "值",
                options=get_field_options(frame, field),
                key=f"{key_prefix}_values_{index}",
                placeholder="选择规则值",
            )
            if values:
                rules.append({"field": field, "type": "categorical", "negate": negate, "values": values})
        else:
            non_null = frame[field].dropna()
            if non_null.empty:
                st.caption("当前字段暂无可用数值。")
                continue
            min_value = float(non_null.min())
            max_value = float(non_null.max())
            operator = st.selectbox(
                "条件",
                options=["区间", "至少", "至多"],
                key=f"{key_prefix}_operator_{index}",
            )
            if operator == "区间":
                values = st.slider(
                    "范围",
                    min_value=float(min_value),
                    max_value=float(max_value),
                    value=(float(min_value), float(max_value)),
                    key=f"{key_prefix}_range_{index}",
                )
                rules.append(
                    {
                        "field": field,
                        "type": "numeric",
                        "operator": operator,
                        "negate": negate,
                        "min": values[0],
                        "max": values[1],
                    }
                )
            else:
                value = st.slider(
                    "阈值",
                    min_value=float(min_value),
                    max_value=float(max_value),
                    value=float(min_value) if operator == "至少" else float(max_value),
                    key=f"{key_prefix}_single_{index}",
                )
                rules.append(
                    {
                        "field": field,
                        "type": "numeric",
                        "operator": operator,
                        "negate": negate,
                        "value": value,
                    }
                )
    return {"enabled": enabled, "mode": mode, "rules": rules}


def apply_rule_group(frame: pd.DataFrame, group: Dict[str, Any]) -> pd.Series:
    mask = pd.Series(True, index=frame.index)
    if not group.get("enabled") or not group.get("rules"):
        return mask

    rule_masks: List[pd.Series] = []
    for rule in group["rules"]:
        if rule["type"] == "categorical":
            current = frame[rule["field"]].astype(str).isin(rule["values"])
        else:
            series = frame[rule["field"]].fillna(-999999)
            if rule["operator"] == "区间":
                current = series.between(rule["min"], rule["max"])
            elif rule["operator"] == "至少":
                current = series >= rule["value"]
            else:
                current = series <= rule["value"]
        if rule.get("negate"):
            current = ~current
        rule_masks.append(current)

    if not rule_masks:
        return mask
    combined = rule_masks[0]
    for current in rule_masks[1:]:
        if group["mode"] == "AND":
            combined = combined & current
        else:
            combined = combined | current
    return combined


def render_sidebar(bundle: Dict[str, Any], show_header: bool = True) -> Dict[str, Any]:
    fact = bundle["fact"]
    latest_summary = bundle["latest_summary"]
    periods = sorted(fact["period"].unique().tolist())
    default_start, default_end = period_defaults(periods, latest_summary["latest_registration_period"])
    if show_header:
        st.markdown('<div class="sidebar-section-title">Analysis Console</div>', unsafe_allow_html=True)
        st.caption("工作台优先支持车型级筛选、逻辑组组合、模板分析和自由映射。")

    render_console_section("数据范围")
    with st.container(border=False):
        period_col1, period_col2 = st.columns(2, gap="small")
        with period_col1:
            period_start = st.selectbox("起始期", options=periods, index=periods.index(default_start), key="wb_period_start")
        with period_col2:
            period_end = st.selectbox("结束期", options=periods, index=periods.index(default_end), key="wb_period_end")
        period_range = normalize_period_range(periods, period_start, period_end)
        st.markdown(
            f'<div class="console-range-summary mono">{period_range[0]} → {period_range[1]}</div>',
            unsafe_allow_html=True,
        )
        meta_col1, meta_col2 = st.columns(2, gap="small")
        with meta_col1:
            grain = st.selectbox("分析粒度", options=list(GRAIN_OPTIONS.keys()), index=0, key="wb_grain")
        with meta_col2:
            metric_focus = st.selectbox(
                "主指标口径",
                options=["上险量", "销量", "双口径总量", "双口径差值"],
                index=0,
                key="wb_metric_focus",
            )
        mode = st.segmented_control(
            "工作模式",
            options=["模板模式", "自由配置"],
            default=st.session_state.get("wb_mode", "模板模式"),
            key="wb_mode",
            selection_mode="single",
        )

        brand_col, manufacturer_col = st.columns(2, gap="small")
        with brand_col:
            brands = st.multiselect(
                "品牌",
                options=sorted(fact["brand_name_display"].dropna().unique().tolist()),
                placeholder="全部品牌",
                key="wb_brands",
            )
        with manufacturer_col:
            manufacturers = st.multiselect(
                "厂商",
                options=sorted(fact["manufacturer_name_display"].dropna().unique().tolist()),
                placeholder="全部厂商",
                key="wb_manufacturers",
            )
        models = st.multiselect(
            "车型",
            options=sorted(fact["canonical_model_name"].dropna().unique().tolist()),
            placeholder="全部车型",
            key="wb_models",
        )
        body_col, size_col = st.columns(2, gap="small")
        with body_col:
            body_forms = st.multiselect(
                "车身",
                options=sorted(fact["body_major"].dropna().unique().tolist()),
                placeholder="全部形式",
                key="wb_body_forms",
            )
        with size_col:
            vehicle_sizes = st.multiselect(
                "级别",
                options=sorted(fact["vehicle_size_class"].dropna().unique().tolist()),
                placeholder="全部级别",
                key="wb_vehicle_sizes",
            )
        energy_col, price_band_col = st.columns(2, gap="small")
        with energy_col:
            energy_types = st.multiselect(
                "能源",
                options=sorted(fact["energy_type_guess"].dropna().unique().tolist()),
                placeholder="全部能源",
                key="wb_energy_types",
            )
        price_frame = fact["price_mid_wan"].dropna()
        if price_frame.empty:
            price_range = (0.0, 60.0)
        else:
            price_range = st.slider(
                "价格区间（万）",
                min_value=float(price_frame.min()),
                max_value=float(price_frame.max()),
                value=(float(price_frame.min()), float(price_frame.max())),
                key="wb_price_range",
            )
        st.markdown(
            f'<div class="console-inline-range mono"><span>{price_range[0]:.2f}万</span><span>{price_range[1]:.2f}万</span></div>',
            unsafe_allow_html=True,
        )
        with price_band_col:
            price_bands = st.multiselect(
                "价格带",
                options=sorted(fact["price_band"].dropna().unique().tolist()),
                placeholder="全部价格带",
                key="wb_price_bands",
            )
        source_col, family_col = st.columns(2, gap="small")
        with source_col:
            source_presence = st.multiselect(
                "覆盖",
                options=sorted(fact["source_presence"].dropna().unique().tolist()),
                placeholder="全部覆盖",
                key="wb_source_presence",
            )
        with family_col:
            source_families = st.multiselect(
                "来源",
                options=["车主手册销量", "NE时代上险量"],
                placeholder="全部来源",
                key="wb_source_families",
            )
        status_col, mapping_col = st.columns(2, gap="small")
        with status_col:
            metadata_status = st.multiselect(
                "状态",
                options=sorted(fact["metadata_status"].dropna().unique().tolist()),
                placeholder="全部状态",
                key="wb_metadata_status",
            )
        with mapping_col:
            mapping_methods = st.multiselect(
                "映射",
                options=sorted(fact["mapping_method"].dropna().unique().tolist()),
                placeholder="全部方式",
                key="wb_mapping_methods",
            )

    render_console_section("条件逻辑组", "单层逻辑关系。")
    with st.container(border=False):
        group_a = render_rule_group_ui("主", "group_a", fact)
        group_b = render_rule_group_ui("附加", "group_b", fact)
        group_join = st.radio("组间关系", options=["AND", "OR"], horizontal=True)

    render_console_section("分析口径")
    with st.container(border=False):
        analytic_col1, analytic_col2 = st.columns(2, gap="small")
        with analytic_col1:
            top_n = st.slider("展示上限", min_value=5, max_value=60, value=24, step=1, key="wb_top_n")
            include_tail = st.toggle("保留长尾", value=True, key="wb_include_tail")
        with analytic_col2:
            show_incomplete = st.toggle("保留缺失值", value=True, key="wb_show_incomplete")

    render_console_section("图形映射")
    with st.container(border=False):
        if mode == "模板模式":
            template = st.selectbox(
                "分析模板",
                options=["车型气泡图", "Top N 排行", "品牌树状图", "时间趋势", "双口径偏差"],
                key="wb_template",
            )
            chart_type = None
            x_field = (
                st.selectbox("X 轴", options=list(NUMERIC_FIELDS.keys()), index=0, key="wb_x_field")
                if template == "车型气泡图"
                else None
            )
            y_field = (
                st.selectbox("Y 轴", options=list(NUMERIC_FIELDS.keys()), index=1, key="wb_y_field")
                if template == "车型气泡图"
                else None
            )
            size_field = (
                st.selectbox("气泡大小", options=list(NUMERIC_FIELDS.keys()), index=2, key="wb_size_field")
                if template == "车型气泡图"
                else None
            )
            color_field = (
                st.selectbox("气泡颜色", options=list(COLOR_FIELDS.keys()), index=0, key="wb_color_field")
                if template == "车型气泡图"
                else None
            )
        else:
            template = "自由配置"
            chart_type = st.selectbox(
                "图表类型",
                options=["气泡图", "横向条形图", "树状图", "趋势折线图", "结果矩阵"],
                key="wb_chart_type",
            )
            x_field = st.selectbox("X / 主指标", options=list(NUMERIC_FIELDS.keys()), index=0, key="wb_x_field")
            y_field = st.selectbox("Y / 次指标", options=list(NUMERIC_FIELDS.keys()), index=1, key="wb_y_field")
            size_field = st.selectbox("Size", options=list(NUMERIC_FIELDS.keys()), index=2, key="wb_size_field")
            color_field = st.selectbox("Color", options=list(COLOR_FIELDS.keys()), index=0, key="wb_color_field")

    render_console_section("视图操作")
    with st.container(border=False):
        view_name = st.text_input("视图名", value="", key="wb_view_name")
        action_col1, action_col2 = st.columns(2, gap="small")
        with action_col1:
            save_view = st.button("Save View", width="stretch", key="wb_save_view")
            add_to_report = st.button("Add to Report", width="stretch", key="wb_add_to_report")
        with action_col2:
            reset_view = st.button("Reset Filters", width="stretch", key="wb_reset_filters")
        st.caption("能源形式字段当前为启发式推断；轴距/尺寸字段待下一轮补维后接入。")

    if reset_view:
        clear_workbench_state()
        st.rerun()

    return {
        "period_range": period_range,
        "grain": grain,
        "metric_focus": metric_focus,
        "mode": mode,
        "brands": brands,
        "manufacturers": manufacturers,
        "models": models,
        "body_forms": body_forms,
        "vehicle_sizes": vehicle_sizes,
        "energy_types": energy_types,
        "price_range": price_range,
        "price_bands": price_bands,
        "source_presence": source_presence,
        "source_families": source_families,
        "metadata_status": metadata_status,
        "mapping_methods": mapping_methods,
        "group_a": group_a,
        "group_b": group_b,
        "group_join": group_join,
        "top_n": top_n,
        "include_tail": include_tail,
        "show_incomplete": show_incomplete,
        "template": template,
        "chart_type": chart_type,
        "x_field": x_field,
        "y_field": y_field,
        "size_field": size_field,
        "color_field": color_field,
        "view_name": view_name,
        "save_view": save_view,
        "add_to_report": add_to_report,
    }


def apply_filters(frame: pd.DataFrame, controls: Dict[str, Any]) -> pd.DataFrame:
    filtered = frame.copy()
    start_period, end_period = controls["period_range"]
    filtered = filtered[(filtered["period"] >= start_period) & (filtered["period"] <= end_period)]

    if controls["brands"]:
        filtered = filtered[filtered["brand_name_display"].isin(controls["brands"])]
    if controls["manufacturers"]:
        filtered = filtered[filtered["manufacturer_name_display"].isin(controls["manufacturers"])]
    if controls["models"]:
        filtered = filtered[filtered["canonical_model_name"].isin(controls["models"])]
    if controls["body_forms"]:
        filtered = filtered[filtered["body_major"].isin(controls["body_forms"])]
    if controls["vehicle_sizes"]:
        filtered = filtered[filtered["vehicle_size_class"].isin(controls["vehicle_sizes"])]
    if controls["energy_types"]:
        filtered = filtered[filtered["energy_type_guess"].isin(controls["energy_types"])]
    if controls["price_bands"]:
        filtered = filtered[filtered["price_band"].isin(controls["price_bands"])]
    if controls["source_presence"]:
        filtered = filtered[filtered["source_presence"].isin(controls["source_presence"])]
    if controls["metadata_status"]:
        filtered = filtered[filtered["metadata_status"].isin(controls["metadata_status"])]
    if controls["mapping_methods"]:
        filtered = filtered[filtered["mapping_method"].isin(controls["mapping_methods"])]

    price_low, price_high = controls["price_range"]
    filtered = filtered[(filtered["price_mid_wan"].isna()) | filtered["price_mid_wan"].between(price_low, price_high)]

    if controls["source_families"]:
        if "车主手册销量" not in controls["source_families"]:
            filtered = filtered[~filtered["has_icauto"].fillna(False)]
        if "NE时代上险量" not in controls["source_families"]:
            filtered = filtered[~filtered["has_ne"].fillna(False)]

    group_masks: List[pd.Series] = []
    for group in [controls["group_a"], controls["group_b"]]:
        if group.get("enabled"):
            group_masks.append(apply_rule_group(filtered, group))

    if group_masks:
        combined = group_masks[0]
        for mask in group_masks[1:]:
            if controls["group_join"] == "AND":
                combined = combined & mask
            else:
                combined = combined | mask
        filtered = filtered[combined]
    return filtered


def aggregate_snapshot(frame: pd.DataFrame, grain: str, metric_focus: str) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(
            columns=[
                "entity_name",
                "sales_volume",
                "registration_volume",
                "model_count",
                "avg_price_wan",
                "avg_retention_pct",
                "brand_name_display",
                "manufacturer_name_display",
                "body_major",
                "vehicle_size_class",
                "vehicle_form",
                "energy_type_guess",
                "source_presence_mode",
                "metadata_status",
                "combined_metric",
                "gap_volume",
                "gap_pct",
                "sales_share_pct",
                "registration_share_pct",
                "selected_metric",
            ]
        )
    entity_col = GRAIN_OPTIONS[grain]
    agg_spec = {
        "sales_volume": ("sales_volume", "sum"),
        "registration_volume": ("registration_volume", "sum"),
        "model_count": ("canonical_model_name", "nunique"),
        "avg_price_wan": ("price_mid_wan", "median"),
        "avg_retention_pct": ("retention_rate_pct", "median"),
        "source_presence_mode": ("source_presence", lambda values: summarize_category(values, "mixed", "mixed")),
        "metadata_status": ("metadata_status", lambda values: summarize_category(values, "待补维", "混合状态")),
    }
    if grain != "品牌":
        agg_spec["brand_name_display"] = ("brand_name_display", lambda values: summarize_category(values, "待补充品牌", "多品牌"))
    if grain != "厂商":
        agg_spec["manufacturer_name_display"] = (
            "manufacturer_name_display",
            lambda values: summarize_category(values, "待补充厂商", "多厂商"),
        )
    agg_spec.update(
        {
            "body_major": ("body_major", lambda values: summarize_category(values, "待补充", "多类型")),
            "vehicle_size_class": ("vehicle_size_class", lambda values: summarize_category(values, "待补充", "多级别")),
            "vehicle_form": ("vehicle_form", lambda values: summarize_category(values, "待补充", "多形式")),
            "energy_type_guess": ("energy_type_guess", lambda values: summarize_category(values, "待补充", "混合能源")),
        }
    )
    aggregated = frame.groupby(entity_col, as_index=False).agg(**agg_spec).rename(columns={entity_col: "entity_name"})
    if grain == "品牌":
        aggregated["brand_name_display"] = aggregated["entity_name"]
    if grain == "厂商":
        aggregated["manufacturer_name_display"] = aggregated["entity_name"]
    aggregated["combined_metric"] = aggregated["sales_volume"] + aggregated["registration_volume"]
    aggregated["gap_volume"] = aggregated["sales_volume"] - aggregated["registration_volume"]
    aggregated["gap_pct"] = aggregated.apply(
        lambda row: round((row["gap_volume"] / row["registration_volume"]) * 100, 2)
        if row["registration_volume"] > 0
        else None,
        axis=1,
    )
    total_sales = aggregated["sales_volume"].sum()
    total_registration = aggregated["registration_volume"].sum()
    aggregated["sales_share_pct"] = safe_series_round(aggregated["sales_volume"], total_sales)
    aggregated["registration_share_pct"] = safe_series_round(aggregated["registration_volume"], total_registration)
    metric_key = METRIC_OPTIONS[metric_focus]
    aggregated["selected_metric"] = aggregated[metric_key]
    return aggregated.sort_values("selected_metric", ascending=False).reset_index(drop=True)


def aggregate_trend(frame: pd.DataFrame, grain: str) -> pd.DataFrame:
    entity_col = GRAIN_OPTIONS[grain]
    trend = (
        frame.groupby(["period", entity_col], as_index=False)
        .agg(
            sales_volume=("sales_volume", "sum"),
            registration_volume=("registration_volume", "sum"),
        )
        .rename(columns={entity_col: "entity_name"})
    )
    trend["combined_metric"] = trend["sales_volume"] + trend["registration_volume"]
    trend["gap_volume"] = trend["sales_volume"] - trend["registration_volume"]
    return trend


def build_query_title(controls: Dict[str, Any], grain: str) -> str:
    start_period, end_period = controls["period_range"]
    parts = []
    if controls["body_forms"]:
        parts.append("/".join(controls["body_forms"]))
    if controls["price_bands"]:
        parts.append("/".join(controls["price_bands"]))
    if controls["brands"]:
        parts.append(f"{len(controls['brands'])} 个品牌")
    if controls["models"]:
        parts.append(f"{len(controls['models'])} 个车型")
    scope = "、".join(parts) if parts else "全量样本"
    analysis_name = controls["template"] if controls["mode"] == "模板模式" else controls["chart_type"]
    if analysis_name and analysis_name.startswith(grain):
        return f"{start_period} 至 {end_period} · {scope} · {analysis_name}"
    return f"{start_period} 至 {end_period} · {scope} · {grain} · {analysis_name}"


def build_query_summary(controls: Dict[str, Any], filtered_models: int) -> str:
    start_period, end_period = controls["period_range"]
    source_scope = " / ".join(controls["source_families"]) if controls["source_families"] else "全部来源"
    if len(source_scope) > 18:
        source_scope = "双源覆盖"
    return f"{start_period} 至 {end_period} · 主口径 {controls['metric_focus']} · 命中车型 {filtered_models} · {source_scope}"


def build_insight_sentence(display_df: pd.DataFrame, controls: Dict[str, Any]) -> str:
    if display_df.empty:
        return "当前筛选尚未命中可视化结果，请放宽价格带、品牌或补维状态限制。"
    leader = display_df.iloc[0]
    second = display_df.iloc[1] if len(display_df) > 1 else None
    metric_name = controls["metric_focus"]
    sentence = f"{leader['entity_name']} 暂居首位，{metric_name} {fmt_int(leader['selected_metric'])}。"
    if second is not None:
        sentence += f" 领先 {second['entity_name']} {fmt_int(leader['selected_metric'] - second['selected_metric'])}。"
    if "avg_price_wan" in display_df.columns and display_df["avg_price_wan"].notna().any():
        sentence += " 已接入价格字段。"
    return sentence


def render_chart_section_header(title: str, summary: str) -> None:
    st.markdown(
        f"""
        <div class="page-section-kicker">Primary View</div>
        <div class="page-section-title">{title}</div>
        <div class="page-section-summary">{summary}</div>
        """,
        unsafe_allow_html=True,
    )


def render_page_stage_intro(title: str, summary: str, items: List[Tuple[str, str]]) -> None:
    render_chart_section_header(title, summary)
    render_primary_meta(items)


def render_primary_meta(items: List[Tuple[str, str]]) -> None:
    markup = "".join(
        f'<span class="primary-meta-pill">{label} <strong>{value}</strong></span>'
        for label, value in items
        if value
    )
    st.markdown(f'<div class="primary-meta-strip">{markup}</div>', unsafe_allow_html=True)


def render_primary_note(text: str) -> None:
    st.markdown(f'<div class="primary-note">{text}</div>', unsafe_allow_html=True)


def render_property_grid(items: List[Dict[str, str]]) -> None:
    cards: List[str] = []
    for item in items:
        cards.append(
            (
                '<div class="property-item">'
                f'<div class="property-label">{item["label"]}</div>'
                f'<div class="property-value">{item["value"]}</div>'
                f'<div class="property-note">{item.get("meta", "")}</div>'
                "</div>"
            )
        )
    st.markdown('<div class="property-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def render_data_table(frame: pd.DataFrame, columns: List[str], max_rows: Optional[int] = None) -> None:
    if frame.empty:
        st.info("当前没有可展示的数据。")
        return
    display = frame.loc[:, columns].copy()
    if max_rows is not None:
        display = display.head(max_rows)
    header = "".join(f"<th>{html.escape(str(col))}</th>" for col in display.columns)
    body_rows: List[str] = []
    for row in display.itertuples(index=False):
        cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in row)
        body_rows.append(f"<tr>{cells}</tr>")
    st.markdown(
        f"""
        <div class="data-table-shell">
            <table class="data-table">
                <thead><tr>{header}</tr></thead>
                <tbody>{''.join(body_rows)}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_list(snapshot_df: pd.DataFrame, controls: Dict[str, Any], grain: str) -> str:
    if snapshot_df.empty:
        render_surface_intro("结果列表", "当前筛选未命中对象，请先放宽时间、价格带或来源条件。")
        return "暂无"

    list_df = snapshot_df.head(6).copy()
    state_key = f"entity_list_selector_{grain}"
    linked_key = f"inspector_selector_{grain}"
    options = list_df["entity_name"].astype(str).tolist()
    current = st.session_state.get(linked_key, options[0])
    if current not in options:
        current = options[0]
    render_surface_intro(
        "Result Set",
        "焦点对象与头部导航。",
    )
    option_labels = {
        row.entity_name: f"{idx:02d}  {row.entity_name}  ·  {controls['metric_focus']} {fmt_int(row.selected_metric)}"
        for idx, row in enumerate(list_df.itertuples(index=False), start=1)
    }
    selected = st.radio(
        "焦点对象",
        options=options,
        index=options.index(current),
        key=state_key,
        label_visibility="collapsed",
        format_func=lambda entity: option_labels.get(entity, str(entity)),
    )
    st.session_state[linked_key] = selected
    st.markdown(
        f'<div class="support-footnote">{fmt_int(snapshot_df["entity_name"].nunique())} 个对象，当前展示前 {len(options)} 个。</div>',
        unsafe_allow_html=True,
    )
    return selected


def build_bubble_chart(display_df: pd.DataFrame, x_field: str, y_field: str, size_field: str, color_field: str) -> go.Figure:
    chart_df = display_df.dropna(subset=[x_field, y_field, size_field]).copy()
    if chart_df.empty:
        return go.Figure()
    fig = px.scatter(
        chart_df,
        x=x_field,
        y=y_field,
        size=size_field,
        color=color_field,
        hover_name="entity_name",
        custom_data=["entity_name", "brand_name_display", "manufacturer_name_display"],
        color_discrete_sequence=THEME_SEQUENCE,
        size_max=36,
    )
    fig.update_traces(marker=dict(line=dict(width=0.45, color="rgba(255,255,255,0.06)"), opacity=0.8))
    return style_plotly_figure(fig, show_x_grid=True, show_y_grid=True)


def build_bar_chart(display_df: pd.DataFrame, metric_field: str, top_n: int) -> go.Figure:
    chart_df = display_df.sort_values(metric_field, ascending=False).head(top_n).iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=chart_df[metric_field],
            y=chart_df["entity_name"],
            orientation="h",
            marker=dict(
                color=chart_df[metric_field],
                colorscale=[[0.0, "#232638"], [0.42, "#5148a8"], [1.0, "#7c66ff"]],
                line=dict(color="rgba(255,255,255,0.05)", width=0.6),
            ),
            customdata=chart_df[["entity_name"]],
            hovertemplate="%{y}<br>%{x:,.0f}<extra></extra>",
        )
    )
    return style_plotly_figure(fig, show_x_grid=True, show_y_grid=False)


def build_treemap(display_df: pd.DataFrame, metric_field: str, top_n: int) -> go.Figure:
    chart_df = display_df.sort_values(metric_field, ascending=False).head(top_n).copy()
    fig = px.treemap(
        chart_df,
        path=["entity_name"],
        values=metric_field,
        color=metric_field,
        color_continuous_scale=[[0.0, "#232638"], [0.42, "#5148a8"], [1.0, "#7c66ff"]],
        custom_data=["entity_name"],
    )
    fig.update_layout(coloraxis_showscale=False)
    style_plotly_figure(fig)
    return fig


def build_line_chart(trend_df: pd.DataFrame, metric_field: str, top_entities: List[str]) -> go.Figure:
    chart_df = trend_df[trend_df["entity_name"].isin(top_entities)].copy()
    fig = px.line(
        chart_df,
        x="period",
        y=metric_field,
        color="entity_name",
        color_discrete_sequence=THEME_SEQUENCE,
    )
    return style_plotly_figure(fig, show_x_grid=False, show_y_grid=True)


def build_chart(
    snapshot_df: pd.DataFrame,
    trend_df: pd.DataFrame,
    controls: Dict[str, Any],
) -> Tuple[go.Figure, pd.DataFrame, str]:
    if snapshot_df.empty:
        return go.Figure(), snapshot_df, "当前条件下没有命中任何样本。"

    template = controls["template"]
    if controls["mode"] == "模板模式":
        if template == "车型气泡图":
            working = snapshot_df.copy()
            figure = build_bubble_chart(
                working,
                NUMERIC_FIELDS[controls["x_field"]],
                NUMERIC_FIELDS[controls["y_field"]],
                NUMERIC_FIELDS[controls["size_field"]],
                COLOR_FIELDS[controls["color_field"]],
            )
            return figure, working, "当前模板优先展示车型在价格、规模与结构上的分布关系。"
        if template == "Top N 排行":
            working = snapshot_df.sort_values("selected_metric", ascending=False).head(controls["top_n"])
            figure = build_bar_chart(working, "selected_metric", controls["top_n"])
            return figure, working, "Top N 模板更适合识别头部车型、品牌或厂商的即时强弱。"
        if template == "品牌树状图":
            working = snapshot_df.sort_values("selected_metric", ascending=False).head(controls["top_n"])
            figure = build_treemap(working, "selected_metric", controls["top_n"])
            return figure, working, "树状图适合快速观察品牌或厂商在当前样本中的结构占比。"
        if template == "时间趋势":
            top_entities = snapshot_df["entity_name"].head(min(6, len(snapshot_df))).tolist()
            figure = build_line_chart(trend_df, METRIC_OPTIONS[controls["metric_focus"]], top_entities)
            return figure, snapshot_df.head(controls["top_n"]), "时间趋势模板优先突出头部对象在所选周期内的持续变化。"
        if template == "双口径偏差":
            working = snapshot_df.sort_values("gap_volume", ascending=False).head(controls["top_n"])
            figure = build_bar_chart(working, "gap_volume", controls["top_n"])
            return figure, working, "该模板用于识别销量与上险量差异最显著的对象。"

    chart_type = controls["chart_type"]
    if chart_type == "气泡图":
        figure = build_bubble_chart(
            snapshot_df,
            NUMERIC_FIELDS[controls["x_field"]],
            NUMERIC_FIELDS[controls["y_field"]],
            NUMERIC_FIELDS[controls["size_field"]],
            COLOR_FIELDS[controls["color_field"]],
        )
    elif chart_type == "树状图":
        figure = build_treemap(snapshot_df, NUMERIC_FIELDS[controls["x_field"]], controls["top_n"])
    elif chart_type == "趋势折线图":
        top_entities = snapshot_df["entity_name"].head(min(6, len(snapshot_df))).tolist()
        figure = build_line_chart(trend_df, NUMERIC_FIELDS[controls["x_field"]], top_entities)
    elif chart_type == "结果矩阵":
        figure = go.Figure()
    else:
        figure = build_bar_chart(snapshot_df, NUMERIC_FIELDS[controls["x_field"]], controls["top_n"])
    return figure, snapshot_df.head(controls["top_n"]), "自由配置允许在当前样本内重组图形映射，但仍受现有底表维度质量限制。"


def resolve_selected_entity(snapshot_df: pd.DataFrame, grain: str) -> Tuple[str, List[str], str]:
    options = snapshot_df["entity_name"].dropna().astype(str).tolist()
    state_key = f"inspector_selector_{grain}"
    if not options:
        return state_key, [], "暂无"
    if grain == "车型":
        preferred = snapshot_df[
            snapshot_df["metadata_status"].eq("已补齐") & snapshot_df["avg_price_wan"].notna()
        ]["entity_name"].astype(str)
        default_entity = preferred.iloc[0] if not preferred.empty else options[0]
    else:
        default_entity = options[0]
    current = st.session_state.get(state_key, default_entity)
    if current not in options:
        current = default_entity
    st.session_state[state_key] = current
    return state_key, options, current


def render_inspector(snapshot_df: pd.DataFrame, trend_df: pd.DataFrame, grain: str, selected_entity: Optional[str] = None) -> None:
    if snapshot_df.empty:
        render_inspector_shell("Inspector", "暂无命中对象", "放宽筛选后这里会显示选中对象的画像、双口径表现和小趋势。")
        return

    state_key, options, default_entity = resolve_selected_entity(snapshot_df, grain)
    if selected_entity is None or selected_entity not in options:
        selected_entity = default_entity
    st.session_state[state_key] = selected_entity
    focus_row = snapshot_df[snapshot_df["entity_name"] == selected_entity].iloc[0]
    meta_parts = []
    brand_name = focus_row.get("brand_name_display")
    manufacturer_name = focus_row.get("manufacturer_name_display")
    if pd.notna(brand_name) and str(brand_name).strip():
        meta_parts.append(f"品牌 {brand_name}")
    if pd.notna(manufacturer_name) and str(manufacturer_name).strip():
        meta_parts.append(f"厂商 {manufacturer_name}")
    body_major = focus_row.get("body_major")
    if pd.notna(body_major) and str(body_major).strip():
        meta_parts.append(f"车身 {body_major}")
    if len(meta_parts) < 3:
        energy_type = focus_row.get("energy_type_guess")
        if pd.notna(energy_type) and str(energy_type).strip():
            meta_parts.append(f"能源 {energy_type}")
    meta = " · ".join(meta_parts) or "当前对象暂无完整画像维度。"
    render_inspector_shell("Inspector", selected_entity, meta)
    render_property_grid(
        [
            {"label": "销量", "value": fmt_int(focus_row["sales_volume"]), "meta": "当前区间"},
            {"label": "上险量", "value": fmt_int(focus_row["registration_volume"]), "meta": "当前区间"},
            {"label": "价格中位数", "value": fmt_wan(focus_row["avg_price_wan"]), "meta": "已补齐价格"},
            {"label": "差值", "value": fmt_int(focus_row["gap_volume"]), "meta": "销量 - 上险"},
        ]
    )

    focus_trend = trend_df[trend_df["entity_name"] == selected_entity].copy()
    if not focus_trend.empty:
        with st.expander("月度短趋势", expanded=False):
            small_fig = go.Figure()
            small_fig.add_trace(
                go.Scatter(
                    x=focus_trend["period"],
                    y=focus_trend["registration_volume"],
                    mode="lines+markers",
                    line=dict(color="#7c66ff", width=2),
                    name="上险量",
                )
            )
            if focus_trend["sales_volume"].sum() > 0:
                small_fig.add_trace(
                    go.Scatter(
                        x=focus_trend["period"],
                        y=focus_trend["sales_volume"],
                        mode="lines+markers",
                        line=dict(color="#f0a54b", width=2),
                        name="销量",
                    )
                )
            small_fig.update_layout(
                height=220,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            )
            style_plotly_figure(small_fig, height=220, show_y_grid=True)
            st.plotly_chart(small_fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="support-panel-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="support-section-title">快捷动作</div>', unsafe_allow_html=True)
    if grain == "车型" and st.button("打开车型档案", width="stretch", key="open_detail_profile"):
        st.session_state["detail_model"] = selected_entity
        st.session_state["requested_page"] = "车型档案"
        st.rerun()
    if st.button("加入报告草稿", width="stretch", key="add_report_from_inspector"):
        st.session_state["report_sections"].append(
            {
                "title": selected_entity,
                "summary": meta,
                "created_at": datetime.now().strftime("%H:%M"),
            }
        )
        st.success("已加入报告草稿。")


def render_workbench(bundle: Dict[str, Any]) -> None:
    shell_col, right_area_col = st.columns([1.34, 3.66], gap="medium")
    with shell_col:
        render_surface_intro("Analysis Console", "筛选、逻辑组、口径与映射。")
        with st.container(height=960, border=False):
            controls = render_sidebar(bundle, show_header=False)

    filtered = apply_filters(bundle["fact"], controls)
    snapshot = aggregate_snapshot(filtered, controls["grain"], controls["metric_focus"])
    trend = aggregate_trend(filtered, controls["grain"])

    with right_area_col:
        main_stage_col, support_col = st.columns([3.54, 0.78], gap="medium")

    if controls["save_view"]:
        st.session_state["saved_views"].append(
            {
                "name": controls["view_name"] or build_query_title(controls, controls["grain"]),
                "summary": build_query_summary(controls, filtered["canonical_model_name"].nunique()),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
        )
        st.success("视图已保存。")
    if controls["add_to_report"]:
        st.session_state["report_sections"].append(
            {
                "title": controls["view_name"] or build_query_title(controls, controls["grain"]),
                "summary": build_query_summary(controls, filtered["canonical_model_name"].nunique()),
                "created_at": datetime.now().strftime("%H:%M"),
            }
        )
        st.success("当前分析已加入报告草稿。")

    title = build_query_title(controls, controls["grain"])
    summary = build_query_summary(controls, filtered["canonical_model_name"].nunique())
    start_period, end_period = controls["period_range"]
    with main_stage_col:
        with st.container(height=960, border=False):
            render_chart_section_header(title, summary)
            render_primary_meta(
                [
                    ("主指标", controls["metric_focus"]),
                    ("粒度", controls["grain"]),
                    ("视图", controls["template"] if controls["mode"] == "模板模式" else controls["chart_type"]),
                ]
            )
            figure, working_table, chart_note = build_chart(snapshot, trend, controls)
            if figure.data:
                st.plotly_chart(figure, use_container_width=True, config={"displaylogo": False})
            else:
                st.info("当前配置未生成主图，请尝试切换模板或放宽筛选条件。")
            note = build_insight_sentence(snapshot, controls)
            if controls["template"] == "车型气泡图":
                note += " 价格与保值率已接入；轴距与尺寸待补维。"
            else:
                note += f" {chart_note}"
            render_primary_note(note)

            export_frame = working_table.copy()
            export_frame = export_frame.rename(
                columns={
                    "entity_name": "对象",
                    "sales_volume": "销量",
                    "registration_volume": "上险量",
                    "combined_metric": "双口径总量",
                    "gap_volume": "差值",
                    "avg_price_wan": "平均指导价(万)",
                    "avg_retention_pct": "中位保值率(%)",
                    "model_count": "车型数",
                }
            )
            with st.expander("查看结果矩阵与导出", expanded=False):
                st.download_button(
                    "Export Current Table",
                    data=export_frame.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
                    file_name="analysis_workbench_export.csv",
                    width="content",
                )
                st.dataframe(
                    export_frame.head(controls["top_n"] if not controls["include_tail"] else len(export_frame)),
                    width="stretch",
                    hide_index=True,
                )

    with support_col:
        with st.container(height=960, border=False):
            selected_entity = render_result_list(snapshot, controls, controls["grain"])
            render_inspector(snapshot, trend, controls["grain"], selected_entity)


def render_standard_page_shell(
    title: str,
    summary: str,
    meta_items: List[Tuple[str, str]],
    main_builder: Callable[[], None],
    support_builder: Callable[[], None],
) -> None:
    main_stage_col, support_col = st.columns([3.54, 0.78], gap="medium")
    with main_stage_col:
        with st.container(height=960, border=False):
            render_chart_section_header(title, summary)
            if meta_items:
                render_primary_meta(meta_items)
            main_builder()
    with support_col:
        with st.container(height=960, border=False):
            support_builder()


def render_insight_home(bundle: Dict[str, Any]) -> None:
    latest = bundle["latest_summary"]
    dual = bundle["dual_summary"]
    gap_preview = bundle["dual_gap_latest"].head(6).copy()
    main_col, support_col = st.columns([3.46, 0.84], gap="medium")
    with main_col:
        with st.container(height=960, border=False):
            render_page_stage_intro(
                "最新一期市场状态与双口径洞察概览",
                "该页面只负责快速看结论、看结构和识别值得继续下钻的对象，不承担复杂筛选。",
                [
                    ("最新双口径", latest["latest_dual_period"]),
                    ("销量周期", latest["latest_sales_period"]),
                    ("上险周期", latest["latest_registration_period"]),
                ],
            )
            render_context_stats(
                [
                    {"label": "统一车型", "value": fmt_int(dual["dual_metric_model_count"]), "meta": "整合后车型池"},
                    {"label": "销量月环比", "value": fmt_pct(latest["sales_mom_pct"]), "meta": latest["latest_sales_period"]},
                    {"label": "上险月环比", "value": fmt_pct(latest["registration_mom_pct"]), "meta": latest["latest_registration_period"]},
                    {"label": "双口径交集", "value": fmt_int(latest["dual_model_count"]), "meta": latest["latest_dual_period"]},
                ]
            )
            left, right = st.columns([1.28, 0.96], gap="large")
            with left:
                render_surface_intro("头部品牌", "品牌结构直接读取最新双口径月度 mart，可快速判断头部集中度与品牌势能变化。")
                brand_df = bundle["brand_latest_dual"].head(12).copy()
                if brand_df.empty:
                    st.info("品牌双口径摘要暂不可用。")
                else:
                    fig = build_bar_chart(
                        brand_df.rename(columns={"brand_name": "entity_name", "combined_metric": "selected_metric"}),
                        "selected_metric",
                        12,
                    )
                    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})
            with right:
                render_surface_intro("偏差预警", "销量与上险量差值最大的对象通常值得优先复核，可能反映渠道节奏或映射问题。")
                alert_df = bundle["dual_gap_latest"].head(12).copy()
                if alert_df.empty:
                    st.info("当前没有双口径偏差预警样本。")
                else:
                    alert_df = alert_df.rename(
                        columns={
                            "canonical_model_name": "车型",
                            "sales_volume": "销量",
                            "registration_volume": "上险量",
                            "gap_volume": "差值",
                        }
                    )
                    render_data_table(alert_df, ["车型", "销量", "上险量", "差值", "mapping_method"], max_rows=12)
            st.markdown('<div class="subpage-divider"></div>', unsafe_allow_html=True)
            render_surface_intro("自动洞察摘要", "由当前底表和最新市场简报自动生成的文本摘要。")
            st.markdown(clean_markdown_excerpt(bundle["report_markdown"]))
    with support_col:
        with st.container(height=960, border=False):
            render_inspector_shell("Summary", "本期观察", "先看头部品牌结构和双口径偏差，再决定是否切入车型详情或数据健康页。")
            render_property_grid(
                [
                    {"label": "销量最新", "value": latest["latest_sales_period"], "meta": "最新销量月份"},
                    {"label": "上险最新", "value": latest["latest_registration_period"], "meta": "最新上险月份"},
                    {"label": "交集车型", "value": fmt_int(latest["dual_model_count"]), "meta": "双源同时存在"},
                    {"label": "待复核差值", "value": fmt_int(len(gap_preview)), "meta": "当前右侧预警样本"},
                ]
            )
            if not gap_preview.empty:
                render_surface_intro("优先下钻", "优先查看差值最大的头部车型。")
                preview_df = gap_preview.rename(columns={"canonical_model_name": "车型", "gap_volume": "差值"})
                st.dataframe(preview_df[["车型", "gap_volume"]].rename(columns={"gap_volume": "差值"}), width="stretch", hide_index=True)


def render_model_profile(bundle: Dict[str, Any]) -> None:
    models = sorted(bundle["model_master"]["canonical_model_name"].dropna().unique().tolist())
    if not models:
        render_page_stage_intro("暂无车型档案", "当前 bundle 中没有可展示的车型主数据，请先检查 workbench marts 与整合底表。", [])
        st.info("车型档案页会在车型主数据恢复后自动显示。")
        return

    current = st.session_state.get("detail_model", models[0])
    if current not in models:
        current = models[0]
    model_name = st.selectbox("车型选择", options=models, index=models.index(current), key="profile_model_selector")
    st.session_state["detail_model"] = model_name

    model_rows = bundle["model_master"][bundle["model_master"]["canonical_model_name"] == model_name]
    if model_rows.empty:
        st.warning("当前车型在主数据中不存在，请重新选择其他车型。")
        return
    model_row = model_rows.iloc[0]
    model_fact = bundle["fact"][bundle["fact"]["canonical_model_name"] == model_name].copy()

    trend = model_fact.groupby("period", as_index=False).agg(
        sales_volume=("sales_volume", "sum"),
        registration_volume=("registration_volume", "sum"),
    )
    main_col, support_col = st.columns([3.46, 0.84], gap="medium")
    with main_col:
        with st.container(height=960, border=False):
            render_page_stage_intro(
                model_name,
                f"品牌 {model_row['brand_name_display']} · 厂商 {model_row['manufacturer_name_display']} · 车身 {model_row['body_major']} · 能源 {model_row['energy_type_guess']}",
                [
                    ("价格带", str(model_row["price_band"])),
                    ("保值率", fmt_pct(model_row["retention_rate_pct"])),
                    ("价格中位数", fmt_wan(model_row["price_mid_wan"])),
                ],
            )
            render_context_stats(
                [
                    {"label": "累计销量", "value": fmt_int(model_fact["sales_volume"].sum()), "meta": "已入库全部月度"},
                    {"label": "累计上险", "value": fmt_int(model_fact["registration_volume"].sum()), "meta": "已入库全部月度"},
                    {"label": "销量月份", "value": fmt_int(model_fact.loc[model_fact["sales_volume"] > 0, "period"].nunique()), "meta": "有销量记录"},
                    {"label": "上险月份", "value": fmt_int(model_fact.loc[model_fact["registration_volume"] > 0, "period"].nunique()), "meta": "有上险记录"},
                ]
            )
            render_surface_intro("月度趋势", "车型档案页优先展示单车型跨时间的销量与上险量变化。")
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=trend["period"], y=trend["registration_volume"], mode="lines+markers", name="上险量", line=dict(color="#7c66ff", width=2.2)))
            if trend["sales_volume"].sum() > 0:
                fig.add_trace(go.Scatter(x=trend["period"], y=trend["sales_volume"], mode="lines+markers", name="销量", line=dict(color="#f0a54b", width=2.2)))
            style_plotly_figure(fig, show_y_grid=True)
            st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})
            st.markdown('<div class="subpage-divider"></div>', unsafe_allow_html=True)
            render_surface_intro("月度明细", "当前车型的月度双口径长表。")
            render_data_table(
                trend.rename(columns={"period": "月份", "sales_volume": "销量", "registration_volume": "上险量"}),
                ["月份", "销量", "上险量"],
            )
    with support_col:
        with st.container(height=960, border=False):
            render_inspector_shell("Profile", model_name, f"{model_row['brand_name_display']} · {model_row['manufacturer_name_display']}")
            render_property_grid(
                [
                    {"label": "品牌", "value": str(model_row["brand_name_display"]), "meta": "品牌"},
                    {"label": "厂商", "value": str(model_row["manufacturer_name_display"]), "meta": "厂商"},
                    {"label": "车身", "value": str(model_row["body_major"]), "meta": "车身形式"},
                    {"label": "能源", "value": str(model_row["energy_type_guess"]), "meta": "启发式补维"},
                ]
            )
            render_surface_intro("档案说明", "车型档案负责承接工作台中的点击下钻，后续会继续补入尺寸、轴距和竞品对比。")


def render_report_center() -> None:
    main_col, support_col = st.columns([3.46, 0.84], gap="medium")
    with main_col:
        with st.container(height=960, border=False):
            render_page_stage_intro(
                "报告草稿与专题输出工作面",
                "当前版本已经打通“工作台 → 报告草稿”的链路。这里负责沉淀视图、章节和模板方向，而不是复杂排版。",
                [
                    ("草稿章节", fmt_int(len(st.session_state["report_sections"]))),
                    ("已保存视图", fmt_int(len(st.session_state["saved_views"]))),
                    ("模板", "3 类"),
                ],
            )
            render_context_stats(
                [
                    {"label": "已保存视图", "value": fmt_int(len(st.session_state["saved_views"])), "meta": "研究工作资产"},
                    {"label": "草稿章节", "value": fmt_int(len(st.session_state["report_sections"])), "meta": "可继续扩写"},
                    {"label": "模板", "value": "3", "meta": "月报 / 洞察 / 专题"},
                    {"label": "输出状态", "value": "Draft", "meta": "本地工作台版"},
                ]
            )
            left, right = st.columns([1.12, 0.88], gap="large")
            with left:
                render_surface_intro("草稿章节", "这里展示从工作台收集到的章节草稿，后续可以继续扩写为 Markdown / Word / PDF 模板。")
                if st.session_state["report_sections"]:
                    draft_df = pd.DataFrame(st.session_state["report_sections"])
                    render_data_table(draft_df, list(draft_df.columns))
                    markdown_buffer = io.StringIO()
                    markdown_buffer.write("# 分析报告草稿\n\n")
                    for section in st.session_state["report_sections"]:
                        markdown_buffer.write(f"## {section['title']}\n\n{section['summary']}\n\n")
                    st.download_button(
                        "Download Draft Markdown",
                        data=markdown_buffer.getvalue().encode("utf-8"),
                        file_name="analysis_report_draft.md",
                    )
                else:
                    st.info("当前还没有加入草稿的章节。可先在分析工作台中点击 Add to Report。")
            with right:
                render_surface_intro("模板方向", "先固定月报、市场洞察和专题研究三类模板，避免报告中心先走向复杂排版工具。")
                for title, copy in [
                    ("月度销量分析报告", "围绕主品牌、主车型和异常差值形成节奏稳定的月报。"),
                    ("市场洞察报告", "服务管理层与汇报场景，强调结论密度和决策信号。"),
                    ("专题研究", "适合价格带、车身形式、品牌格局等聚焦问题的专题输出。"),
                ]:
                    st.markdown(
                        f"""
                        <div class="report-card">
                            <div class="inspector-kicker">Template</div>
                            <div class="surface-title">{title}</div>
                            <div class="surface-copy">{copy}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
    with support_col:
        with st.container(height=960, border=False):
            render_inspector_shell("Workspace", "报告资产", "这里聚焦当前已经沉淀下来的工作成果，后续会继续扩展成真正的模板输出台。")
            render_property_grid(
                [
                    {"label": "视图", "value": fmt_int(len(st.session_state["saved_views"])), "meta": "已保存"},
                    {"label": "章节", "value": fmt_int(len(st.session_state["report_sections"])), "meta": "草稿中"},
                    {"label": "模板", "value": "3", "meta": "已定义"},
                    {"label": "阶段", "value": "Draft", "meta": "等待导出"},
                ]
            )
            if st.session_state["saved_views"]:
                render_surface_intro("最近视图", "可复用的分析视图。")
                views_df = pd.DataFrame(st.session_state["saved_views"]).head(6)
                render_data_table(views_df, list(views_df.columns))


def render_data_health(bundle: Dict[str, Any]) -> None:
    queue = bundle["queue_summary"]
    mapping = bundle["mapping_review_summary"]
    workbench = bundle["workbench_summary"]
    main_col, support_col = st.columns([3.46, 0.84], gap="medium")
    with main_col:
        with st.container(height=960, border=False):
            render_page_stage_intro(
                "覆盖率、映射风险与补维队列总览",
                "数据健康页负责展示双源覆盖、映射质量、缺失维度和补维优先级，让分析结果始终带着可信度上下文出现。",
                [
                    ("待补维", fmt_int(queue["queue_model_count"])),
                    ("高风险映射", fmt_int(mapping["high_risk_count"])),
                    ("价格就绪", fmt_int(workbench["price_ready_models"])),
                ],
            )
            render_context_stats(
                [
                    {"label": "待补维车型", "value": fmt_int(queue["queue_model_count"]), "meta": "registration_only 车型"},
                    {"label": "P0 队列", "value": fmt_int(queue["p0_count"]), "meta": "高热优先"},
                    {"label": "高风险映射", "value": fmt_int(mapping["high_risk_count"]), "meta": "需人工复核"},
                    {"label": "价格可视化就绪", "value": fmt_int(workbench["price_ready_models"]), "meta": "已解析价格中位数"},
                ]
            )
            left, right = st.columns([1.04, 0.96], gap="large")
            with left:
                render_surface_intro("来源覆盖", "当前双源覆盖并不对称。NE 时代提供更广的上险量活跃车型池，车主手册提供更稳定的销量与属性补充。")
                coverage_df = pd.DataFrame(
                    [
                        {"来源": "车主手册", "车型数": bundle["dual_summary"]["icauto_model_count"]},
                        {"来源": "NE时代", "车型数": bundle["dual_summary"]["ne_active_model_count"]},
                        {"来源": "统一后", "车型数": bundle["dual_summary"]["dual_metric_model_count"]},
                    ]
                )
                coverage_fig = build_bar_chart(coverage_df.rename(columns={"来源": "entity_name", "车型数": "selected_metric"}), "selected_metric", 3)
                st.plotly_chart(coverage_fig, use_container_width=True, config={"displaylogo": False})
            with right:
                render_surface_intro("补维队列", "P0 / P1 队列会直接影响工作台中价格、品牌和车型属性的完整性，也是下一轮扩维的第一优先级。")
                queue_df = bundle["enrichment_queue"].head(12).rename(
                    columns={
                        "canonical_model_name": "车型",
                        "registration_volume": "最新上险量",
                        "priority_tier": "优先级",
                        "mapping_method": "映射方式",
                    }
                )
                if queue_df.empty:
                    st.info("当前没有补维排队样本。")
                else:
                    render_data_table(queue_df, ["车型", "最新上险量", "优先级", "映射方式"], max_rows=12)
    with support_col:
        with st.container(height=960, border=False):
            render_inspector_shell("Health", "治理摘要", "双源覆盖、补维优先级和映射风险会共同决定工作台可视化质量与可信度。")
            render_property_grid(
                [
                    {"label": "待补维", "value": fmt_int(queue["queue_model_count"]), "meta": "queue"},
                    {"label": "P0", "value": fmt_int(queue["p0_count"]), "meta": "高优先"},
                    {"label": "高风险", "value": fmt_int(mapping["high_risk_count"]), "meta": "映射复核"},
                    {"label": "价格就绪", "value": fmt_int(workbench["price_ready_models"]), "meta": "可视化字段"},
                ]
            )


def main() -> None:
    st.set_page_config(page_title="Car Sales Analysis Terminal", layout="wide", initial_sidebar_state="collapsed")
    inject_theme()
    init_state()
    query_page = st.query_params.get("page")
    if isinstance(query_page, list):
        query_page = query_page[0] if query_page else None
    if query_page in PAGES:
        st.session_state["nav_page"] = query_page
    requested_page = st.session_state.pop("requested_page", None)
    if requested_page in PAGES:
        st.session_state["nav_page"] = requested_page
    bundle = get_bundle(get_bundle_signature())
    page = st.session_state.get("nav_page", PAGES[0])
    st.query_params["page"] = page
    render_app_topbar(page, bundle)

    if page == "分析工作台":
        render_workbench(bundle)
    elif page == "洞察首页":
        render_insight_home(bundle)
    elif page == "车型档案":
        render_model_profile(bundle)
    elif page == "报告中心":
        render_report_center()
    else:
        render_data_health(bundle)


if __name__ == "__main__":
    main()
