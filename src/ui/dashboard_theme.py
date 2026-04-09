from __future__ import annotations

import html
from typing import Dict, List, Optional

import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --bg-app: #101116;
            --bg-shell: #0d0e13;
            --bg-sidebar: #0c0d12;
            --bg-pane: #13161d;
            --bg-pane-alt: #171b23;
            --bg-hover: #1c212b;
            --bg-selected: #1e2430;
            --bg-elevated: #1c202b;
            --line: #202530;
            --line-strong: #2d3442;
            --text: #eef1f7;
            --text-secondary: #a8afbe;
            --text-muted: #788094;
            --accent: #7b6ef6;
            --accent-strong: #8b7fff;
            --accent-soft: rgba(123, 110, 246, 0.14);
            --success: #43c18b;
            --warning: #f3a63b;
            --danger: #f06d7c;
            --radius-lg: 14px;
            --radius-md: 11px;
            --radius-sm: 9px;
            --shadow-none: none;
            --font-ui: "SF Pro Text", "SF Pro Display", ui-sans-serif, system-ui, -apple-system,
                BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
            --font-mono: "SF Mono", "JetBrains Mono", "IBM Plex Mono", Menlo, monospace;
            --fs-3xs: 10px;
            --fs-2xs: 11px;
            --fs-xs: 12px;
            --fs-sm: 12px;
            --fs-md: 13px;
            --fs-lg: 14px;
            --fs-xl: 16px;
            --fs-2xl: 20px;
            --type-kicker: 10px;
            --type-meta: 11px;
            --type-ui: 12px;
            --type-stat: 13px;
            --type-title-sm: 14px;
            --type-title-lg: 20px;
            --lh-kicker: 12px;
            --lh-meta: 15px;
            --lh-ui: 16px;
            --lh-stat: 16px;
            --lh-title-sm: 17px;
            --lh-title-lg: 24px;
            --track-kicker: 0.14em;
            --track-meta: 0.01em;
            --track-ui: 0;
            --track-title: -0.016em;
            --track-title-lg: -0.038em;
            --lh-tight: 1.2;
            --lh-base: 1.5;
        }

        html,
        body,
        [class*="css"] {
            font-family: var(--font-ui);
        }

        html,
        body {
            background: var(--bg-shell) !important;
            color: var(--text) !important;
        }

        body {
            font-size: 12px;
            line-height: var(--lh-base);
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(124, 102, 255, 0.08), transparent 22%),
                linear-gradient(180deg, #0f1117 0%, #101116 42%, #0f1015 100%) !important;
            color: var(--text) !important;
        }

        header[data-testid="stHeader"],
        [data-testid="stToolbar"] {
            display: none !important;
        }

        [data-testid="stAppViewContainer"],
        [data-testid="stSidebar"],
        .stApp,
        .stApp p,
        .stApp li,
        .stApp label,
        .stApp span,
        .stApp div[data-testid="stMarkdownContainer"],
        .stApp div[data-testid="stText"],
        .stApp [data-testid="stWidgetLabel"] {
            color: var(--text) !important;
            opacity: 1 !important;
        }

        [data-testid="stAppViewContainer"] > .main {
            background: transparent !important;
        }

        .block-container {
            max-width: 100%;
            padding-top: 0.18rem;
            padding-bottom: 0.8rem;
            padding-left: 0.76rem;
            padding-right: 0.76rem;
        }

        section[data-testid="stSidebar"] {
            display: none !important;
            width: 52px !important;
            min-width: 52px !important;
            max-width: 52px !important;
            background:
                linear-gradient(180deg, rgba(255,255,255,0.01) 0%, rgba(255,255,255,0) 100%),
                var(--bg-sidebar) !important;
            border-right: 1px solid var(--line) !important;
            box-shadow: inset -1px 0 0 rgba(255,255,255,0.02) !important;
        }

        section[data-testid="stSidebar"][aria-expanded="false"] {
            width: 52px !important;
            min-width: 52px !important;
            max-width: 52px !important;
            margin-left: 0 !important;
            transform: none !important;
        }

        section[data-testid="stSidebar"][aria-expanded="false"] > div {
            width: 52px !important;
            min-width: 52px !important;
            max-width: 52px !important;
        }

        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stSidebarNav"],
        [data-testid="stSidebarCollapseButton"] {
            display: none !important;
        }

        section[data-testid="stSidebar"] .block-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            height: 100%;
            padding-top: 0.56rem;
            padding-left: 0.22rem;
            padding-right: 0.22rem;
            padding-bottom: 0.72rem;
        }

        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapseButton"],
        button[kind="header"][aria-label*="sidebar"],
        button[kind="header"][aria-label*="Sidebar"] {
            display: none !important;
            opacity: 0 !important;
            pointer-events: none !important;
            width: 0 !important;
            height: 0 !important;
            overflow: hidden !important;
        }

        .mono {
            font-family: var(--font-mono);
            font-variant-numeric: tabular-nums;
        }

        h1,
        h2,
        h3,
        h4 {
            color: var(--text) !important;
            letter-spacing: -0.03em;
            font-weight: 620;
        }

        .stCaption,
        .stApp [data-testid="stCaptionContainer"],
        .small-note,
        .surface-copy,
        .surface-note,
        .terminal-subtitle,
        .metric-meta,
        .inspector-meta,
        .inline-note,
        .context-meta {
            color: var(--text-secondary) !important;
        }

        .sidebar-brand {
            width: 100%;
            padding: 0.02rem 0 0.62rem;
            margin-bottom: 0.46rem;
            border-bottom: 1px solid var(--line);
            display: flex;
            justify-content: center;
        }

        .sidebar-brand-badge {
            width: 26px;
            height: 26px;
            border-radius: 9px;
            display: grid;
            place-items: center;
            border: 1px solid rgba(255,255,255,0.06);
            background:
                radial-gradient(circle at top right, rgba(123,110,246,0.22), transparent 44%),
                rgba(255,255,255,0.02);
            color: var(--text);
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            font-weight: 650;
            letter-spacing: 0.05em;
        }

        .sidebar-brand-meta,
        .sidebar-section-note {
            font-size: 0.75rem;
            line-height: 1.5;
            color: var(--text-secondary);
        }

        .sidebar-divider {
            height: 1px;
            width: 28px;
            background: var(--line);
            margin: 0.76rem auto;
        }

        .sidebar-section-title {
            display: none;
        }

        .app-topbar-shell {
            padding-top: 0;
        }

        .app-topbar-main {
            display: grid;
            grid-template-columns: minmax(0, 1.05fr) minmax(420px, 1.22fr) auto;
            align-items: center;
            gap: 0.9rem;
        }

        .app-topbar-copy {
            display: flex;
            align-items: baseline;
            gap: 0.48rem;
            min-width: 0;
            padding: 0.02rem 0 0.04rem;
        }

        .app-topbar-title {
            flex: 0 0 auto;
            font-size: var(--type-title-sm);
            line-height: var(--lh-title-sm);
            letter-spacing: var(--track-title);
            font-weight: 610;
            color: var(--text);
            white-space: nowrap;
        }

        .app-topbar-subtitle {
            min-width: 0;
            font-size: var(--type-kicker);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-meta);
            color: var(--text-muted);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .app-topbar-badges {
            display: flex;
            justify-content: flex-end;
            flex-wrap: wrap;
            gap: 0.24rem;
            padding-top: 0.02rem;
        }

        .app-topbar-nav {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.38rem;
            align-items: center;
        }

        .app-topbar-nav-item {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.34rem;
            min-height: 32px;
            padding: 0 0.54rem;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.06);
            background: rgba(255,255,255,0.02);
            color: var(--text-secondary);
            text-decoration: none;
            transition: background 140ms ease, border-color 140ms ease, color 140ms ease, transform 140ms ease;
        }

        .app-topbar-nav-item:hover {
            background: rgba(255,255,255,0.035);
            border-color: rgba(255,255,255,0.09);
            color: var(--text);
            transform: translateY(-0.5px);
        }

        .app-topbar-nav-item.is-active {
            background: rgba(124, 102, 255, 0.14);
            border-color: rgba(124, 102, 255, 0.22);
            color: var(--text);
            box-shadow: inset 1px 0 0 var(--accent);
        }

        .app-topbar-nav-icon {
            display: inline-grid;
            place-items: center;
            width: 14px;
            height: 14px;
            color: currentColor;
            opacity: 0.95;
            flex: 0 0 auto;
        }

        .app-topbar-nav-icon svg {
            width: 14px;
            height: 14px;
            fill: none;
            stroke: currentColor;
            stroke-width: 1.35;
            stroke-linecap: round;
            stroke-linejoin: round;
        }

        .app-topbar-nav-label {
            font-size: var(--type-ui);
            line-height: var(--lh-ui);
            letter-spacing: var(--track-ui);
            font-weight: 560;
            white-space: nowrap;
        }

        .app-topbar-badge {
            display: inline-flex;
            align-items: center;
            padding: 0.1rem 0.34rem;
            border-radius: 999px;
            border: 1px solid rgba(255,255,255,0.08);
            background: rgba(255,255,255,0.02);
            color: var(--text-secondary);
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            font-weight: 540;
        }

        .app-topbar-divider {
            height: 1px;
            background: rgba(255,255,255,0.06);
            margin: 0.24rem 0 0.38rem;
        }

        .terminal-banner {
            margin-bottom: 0.52rem;
            padding: 0.28rem 0.16rem 0.48rem;
            border: 0;
            border-bottom: 1px solid rgba(255,255,255,0.06);
            border-radius: 0;
            display: grid;
            grid-template-columns: minmax(0, 1fr) auto;
            align-items: center;
            gap: 0.72rem;
            background: transparent;
            box-shadow: none;
        }

        .terminal-banner-top {
            display: flex;
            align-items: center;
            gap: 0.48rem;
            min-width: 0;
        }

        .terminal-title {
            flex: 0 0 auto;
            font-size: var(--type-title-sm);
            line-height: var(--lh-title-sm);
            font-weight: 610;
            letter-spacing: var(--track-title);
            color: var(--text);
            white-space: nowrap;
        }

        .terminal-subtitle {
            min-width: 0;
            max-width: none;
            font-size: var(--type-kicker);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-meta);
            color: var(--text-muted);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .badge-row {
            display: flex;
            flex-wrap: wrap;
            justify-content: flex-end;
            gap: 0.24rem;
            margin-top: 0;
        }

        .badge {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            border: 1px solid rgba(255,255,255,0.08);
            background: rgba(255,255,255,0.02);
            color: var(--text-secondary) !important;
            padding: 0.1rem 0.34rem;
            border-radius: 999px;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            font-weight: 540;
            letter-spacing: var(--track-meta);
        }

        .hero-block {
            margin-bottom: 0.48rem;
            padding-bottom: 0.38rem;
            border-bottom: 1px solid rgba(255,255,255,0.045);
        }

        .eyebrow {
            margin-bottom: 0.14rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted) !important;
        }

        .hero-title {
            margin: 0 0 0.24rem;
            font-size: var(--type-title-lg);
            line-height: var(--lh-title-lg);
            font-weight: 620;
            letter-spacing: var(--track-title-lg);
            color: var(--text) !important;
        }

        .hero-copy {
            margin: 0;
            max-width: 88ch;
            font-size: var(--type-ui);
            line-height: var(--lh-ui);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary) !important;
        }

        .metric-strip {
            margin-bottom: 0.75rem;
        }

        .context-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(132px, 1fr));
            gap: 0.38rem;
            margin-bottom: 0.68rem;
        }

        .context-stat {
            min-height: 68px;
            padding: 0.58rem 0.64rem 0.62rem;
            border: 1px solid rgba(255,255,255,0.05);
            border-radius: 12px;
            background: linear-gradient(180deg, rgba(255,255,255,0.016), rgba(255,255,255,0.008));
        }

        .metric-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(136px, 1fr));
            gap: 0;
            border: 1px solid var(--line);
            border-radius: 12px;
            overflow: hidden;
            background: linear-gradient(180deg, rgba(255,255,255,0.015), rgba(255,255,255,0.005));
        }

        .metric-card {
            min-height: 82px;
            padding: 0.76rem 0.82rem;
            background: transparent;
            border-right: 1px solid var(--line);
        }

        .metric-grid > .metric-card:last-child {
            border-right: 0;
        }

        .metric-label,
        .context-label {
            display: block;
            margin-bottom: 0.24rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            text-transform: uppercase;
            letter-spacing: var(--track-kicker);
            font-weight: 650;
            color: var(--text-muted) !important;
        }

        .metric-value,
        .context-value {
            display: block;
            font-size: var(--type-title-sm);
            line-height: var(--lh-title-sm);
            font-weight: 610;
            letter-spacing: var(--track-title);
            color: var(--text) !important;
            font-variant-numeric: tabular-nums;
        }

        .metric-meta,
        .context-meta {
            display: block;
            margin-top: 0.18rem;
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary) !important;
        }

        .surface {
            margin-bottom: 0.3rem;
            padding: 0;
        }

        .subpage-shell,
        .subpage-support-shell {
            height: calc(100vh - 1.68rem);
            overflow-y: auto;
            padding-right: 0.18rem;
        }

        .subpage-stack > div[data-testid="stVerticalBlock"] {
            gap: 0.72rem;
        }

        .subpage-divider {
            height: 1px;
            margin: 0.18rem 0 0;
            background: rgba(255,255,255,0.05);
        }

        .console-shell {
            position: relative;
        }

        .console-frame {
            border: 1px solid rgba(255,255,255,0.04);
            border-radius: 13px;
            background: linear-gradient(180deg, rgba(255,255,255,0.016), rgba(255,255,255,0.004));
            padding: 0.68rem 0.72rem 0.76rem;
            height: calc(100vh - 1.75rem);
            overflow-y: auto;
        }

        .main-stage-shell,
        .support-shell {
            height: calc(100vh - 1.75rem);
            overflow-y: auto;
            padding-right: 0.18rem;
        }

        .console-title {
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted);
            margin-bottom: 0.16rem;
        }

        .console-copy {
            color: var(--text-secondary);
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            margin-bottom: 0.42rem;
        }

        .console-section {
            margin: 0.3rem 0 0.12rem;
            padding-top: 0.3rem;
            border-top: 1px solid rgba(255,255,255,0.045);
        }

        .console-section:first-of-type {
            margin-top: 0.14rem;
            padding-top: 0;
            border-top: 0;
        }

        .console-section-title {
            margin-bottom: 0.1rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted);
        }

        .console-section-copy {
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary);
        }

        .console-range-summary {
            margin: -0.06rem 0 0.36rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            text-align: right;
            color: var(--text-muted);
            font-variant-numeric: tabular-nums;
        }

        .surface-title,
        .page-section-kicker {
            margin-bottom: 0.18rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted) !important;
        }

        .page-section-title {
            margin-bottom: 0.14rem;
            font-size: var(--type-title-lg);
            line-height: var(--lh-title-lg);
            font-weight: 610;
            color: var(--text) !important;
            letter-spacing: var(--track-title-lg);
        }

        .surface-copy,
        .page-section-summary {
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary) !important;
        }

        .primary-meta-strip {
            display: flex;
            flex-wrap: wrap;
            gap: 0.28rem;
            margin: 0 0 0.44rem;
        }

        .primary-meta-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.28rem;
            padding: 0.15rem 0.32rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.016);
            border: 1px solid rgba(255,255,255,0.038);
            color: var(--text-secondary);
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: 0.02em;
            text-transform: uppercase;
            font-weight: 600;
        }

        .primary-meta-pill strong {
            color: var(--text);
            font-weight: 610;
            letter-spacing: 0;
            text-transform: none;
        }

        .primary-note {
            margin-top: 0.3rem;
            padding-top: 0.3rem;
            border-top: 1px solid rgba(255,255,255,0.045);
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary);
        }

        .surface-note {
            border-top: 1px solid var(--line);
            padding-top: 0.52rem;
            margin-top: 0.55rem;
        }

        .inspector-card,
        .report-card {
            border: 0;
            background: transparent;
            border-radius: 0;
            box-shadow: var(--shadow-none);
        }

        .inspector-card,
        .report-card {
            padding: 0;
            margin-bottom: 0.42rem;
        }

        .inspector-kicker {
            margin-bottom: 0.14rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted) !important;
        }

        .inspector-title {
            margin-bottom: 0.14rem;
            font-size: var(--type-title-sm);
            line-height: var(--lh-title-sm);
            font-weight: 610;
            color: var(--text) !important;
            letter-spacing: var(--track-title);
        }

        .inspector-meta {
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary) !important;
        }

        .property-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0;
            margin: 0.32rem 0 0.42rem;
            border: 1px solid rgba(255,255,255,0.042);
            border-radius: 10px;
            overflow: hidden;
            background: rgba(255,255,255,0.012);
        }

        .property-item {
            padding: 0.46rem 0.5rem;
            background: transparent;
            border-right: 1px solid rgba(255,255,255,0.04);
            border-bottom: 1px solid rgba(255,255,255,0.04);
        }

        .property-item:nth-child(2n) {
            border-right: 0;
        }

        .property-item:nth-last-child(-n + 2) {
            border-bottom: 0;
        }

        .property-label {
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            text-transform: uppercase;
            letter-spacing: 0.12em;
            font-weight: 650;
            color: var(--text-muted);
            margin-bottom: 0.18rem;
        }

        .property-value {
            font-size: var(--type-stat);
            line-height: var(--lh-stat);
            letter-spacing: var(--track-ui);
            font-weight: 610;
            color: var(--text);
            font-variant-numeric: tabular-nums;
        }

        .property-note {
            margin-top: 0.14rem;
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary);
        }

        .support-section-title {
            margin: 0.5rem 0 0.22rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted);
        }

        .support-panel-divider {
            height: 1px;
            margin: 0.48rem 0 0.24rem;
            background: rgba(255,255,255,0.05);
        }

        .support-footnote {
            margin-top: 0.3rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            color: var(--text-muted);
        }

        .data-table-shell {
            margin-top: 0.18rem;
            border: 1px solid rgba(255,255,255,0.05);
            border-radius: 12px;
            overflow: hidden;
            background: rgba(255,255,255,0.012);
        }

        .data-table {
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
        }

        .data-table thead th {
            padding: 0.5rem 0.58rem;
            border-bottom: 1px solid rgba(255,255,255,0.06);
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-kicker);
            text-transform: uppercase;
            font-weight: 650;
            color: var(--text-muted);
            text-align: left;
            background: rgba(255,255,255,0.018);
        }

        .data-table tbody td {
            padding: 0.48rem 0.58rem;
            border-bottom: 1px solid rgba(255,255,255,0.04);
            font-size: var(--type-ui);
            line-height: var(--lh-ui);
            letter-spacing: var(--track-ui);
            color: var(--text);
            vertical-align: top;
            word-break: break-word;
        }

        .data-table tbody tr:last-child td {
            border-bottom: 0;
        }

        .data-table tbody tr:nth-child(even) td {
            background: rgba(255,255,255,0.012);
        }

        .console-inline-range {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 0.16rem 0 0.14rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            color: var(--text-secondary);
            font-variant-numeric: tabular-nums;
        }

        .list-shell {
            margin-bottom: 0.55rem;
        }

        .list-summary {
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text-secondary);
            margin-bottom: 0.32rem;
        }

        .result-compact-list {
            display: flex;
            flex-direction: column;
            gap: 0.06rem;
            margin-top: 0.18rem;
        }

        .result-compact-row {
            display: grid;
            grid-template-columns: 24px 1fr;
            gap: 0.38rem;
            align-items: center;
            padding: 0.2rem 0.08rem;
            border-radius: 10px;
            border: 1px solid transparent;
            background: transparent;
        }

        .result-compact-row.is-selected {
            background: rgba(255,255,255,0.028);
            border-color: rgba(255,255,255,0.06);
        }

        .result-rank {
            font-family: var(--font-mono);
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            color: var(--text-muted);
            text-align: right;
            font-variant-numeric: tabular-nums;
        }

        .result-main {
            min-width: 0;
        }

        .result-name {
            font-size: var(--type-meta);
            line-height: var(--lh-meta);
            letter-spacing: var(--track-ui);
            color: var(--text);
            font-weight: 560;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .result-metric {
            margin-top: 0.02rem;
            font-size: var(--type-kicker);
            line-height: var(--lh-kicker);
            letter-spacing: var(--track-meta);
            color: var(--text-secondary);
        }

        .stSelectbox,
        .stMultiSelect,
        .stTextInput,
        .stNumberInput,
        .stSlider,
        .stRadio,
        .stToggle {
            margin-bottom: 0.1rem !important;
        }

        .stExpander {
            border: 1px solid rgba(255,255,255,0.05) !important;
            border-radius: 12px !important;
            background: rgba(255,255,255,0.012) !important;
            box-shadow: none !important;
            margin-bottom: 0.26rem !important;
        }

        .stExpander > details > summary {
            color: var(--text) !important;
            font-weight: 570 !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            letter-spacing: var(--track-ui) !important;
        }

        .stSelectbox [data-baseweb="select"] > div,
        .stMultiSelect [data-baseweb="select"] > div,
        .stTextInput [data-baseweb="input"] > div,
        .stNumberInput [data-baseweb="input"] > div,
        .stTextArea textarea,
        input[type="text"],
        textarea {
            min-height: 26px !important;
            border-radius: 7px !important;
            background: rgba(255,255,255,0.014) !important;
            border: 1px solid rgba(255,255,255,0.038) !important;
            box-shadow: none !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            display: flex !important;
            align-items: center !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }

        .stSelectbox [data-baseweb="select"] > div > div:first-child,
        .stMultiSelect [data-baseweb="select"] > div > div:first-child,
        .stTextInput [data-baseweb="input"] > div > div:first-child,
        .stNumberInput [data-baseweb="input"] > div > div:first-child {
            display: flex !important;
            align-items: center !important;
            min-height: 100% !important;
            width: 100% !important;
        }

        .stSelectbox [data-baseweb="select"] input,
        .stMultiSelect [data-baseweb="select"] input,
        .stSelectbox [data-baseweb="select"] span,
        .stMultiSelect [data-baseweb="select"] span,
        .stSelectbox [data-baseweb="select"] div,
        .stMultiSelect [data-baseweb="select"] div,
        .stTextInput input,
        .stTextArea textarea {
            color: var(--text) !important;
            fill: var(--text) !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            letter-spacing: var(--track-ui) !important;
            display: flex !important;
            align-items: center !important;
        }

        .stSelectbox [data-baseweb="select"] input::placeholder,
        .stMultiSelect [data-baseweb="select"] input::placeholder,
        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {
            color: var(--text-muted) !important;
            -webkit-text-fill-color: var(--text-muted) !important;
        }

        .stSelectbox [data-baseweb="select"] > div:hover,
        .stMultiSelect [data-baseweb="select"] > div:hover,
        .stTextInput [data-baseweb="input"] > div:hover {
            border-color: rgba(255,255,255,0.07) !important;
            background: rgba(255,255,255,0.022) !important;
        }

        .stSelectbox [data-baseweb="select"] > div:focus-within,
        .stMultiSelect [data-baseweb="select"] > div:focus-within,
        .stTextInput [data-baseweb="input"] > div:focus-within {
            border-color: rgba(124, 102, 255, 0.5) !important;
            box-shadow: 0 0 0 3px rgba(124, 102, 255, 0.10) !important;
        }

        [data-baseweb="popover"],
        [role="listbox"],
        ul[role="listbox"] {
            background: #12151c !important;
            border: 1px solid var(--line) !important;
            border-radius: 12px !important;
            box-shadow: 0 18px 60px rgba(0, 0, 0, 0.36) !important;
        }

        [data-baseweb="popover"] li,
        [data-baseweb="popover"] [role="option"],
        [role="listbox"] li,
        [role="listbox"] [role="option"],
        ul[role="listbox"] li {
            color: var(--text) !important;
            background: transparent !important;
        }

        [data-baseweb="popover"] li:hover,
        [data-baseweb="popover"] [role="option"]:hover,
        [role="listbox"] li:hover,
        [role="listbox"] [role="option"]:hover,
        ul[role="listbox"] li:hover {
            background: var(--bg-hover) !important;
        }

        [aria-selected="true"] {
            background: var(--accent-soft) !important;
            color: #e7e3ff !important;
        }

        .stSelectbox label,
        .stMultiSelect label,
        .stRadio label,
        .stToggle label,
        .stSlider label {
            color: var(--text) !important;
            font-size: var(--type-meta) !important;
            line-height: var(--lh-meta) !important;
            font-weight: 520 !important;
            letter-spacing: var(--track-meta) !important;
        }

        .stApp [data-testid="stSelectbox"] label p,
        .stApp [data-testid="stMultiSelect"] label p,
        .stApp [data-testid="stRadio"] label p,
        .stApp [data-testid="stToggle"] label p,
        .stApp [data-testid="stSlider"] label p,
        .stApp [data-testid="stWidgetLabel"] p {
            font-size: var(--type-meta) !important;
            line-height: var(--lh-meta) !important;
            letter-spacing: var(--track-meta) !important;
            font-weight: 520 !important;
        }

        .stCaption p {
            font-size: var(--type-kicker) !important;
            line-height: 14px !important;
            letter-spacing: var(--track-meta) !important;
            color: var(--text-muted) !important;
        }

        .stSlider [data-baseweb="slider"] * {
            color: var(--text) !important;
        }

        .stSlider [data-testid="stSliderThumbValue"],
        .stSlider [data-testid="stSliderTickBar"] {
            display: none !important;
        }

        .stSlider [data-baseweb="slider"] {
            min-height: auto !important;
            display: block !important;
            overflow: visible !important;
            padding: 0 4px !important;
            border: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
        }

        .stSlider [data-baseweb="slider"] [role="slider"] {
            background: var(--accent) !important;
            box-shadow: 0 0 0 2px #0f1117 !important;
        }

        .stSlider [data-baseweb="slider"] [data-testid="stTickBarMin"],
        .stSlider [data-baseweb="slider"] [data-testid="stTickBarMax"] {
            background: rgba(124, 102, 255, 0.18) !important;
        }

        .stMultiSelect [data-baseweb="tag"] {
            border-radius: 999px !important;
            background: rgba(124, 102, 255, 0.12) !important;
            border: 1px solid rgba(124, 102, 255, 0.16) !important;
            color: #d7d1ff !important;
            font-size: var(--fs-3xs) !important;
        }

        .stButton > button,
        .stDownloadButton > button {
            min-height: 28px !important;
            border-radius: 9px !important;
            border: 1px solid var(--line) !important;
            background: var(--bg-pane-alt) !important;
            color: var(--text) !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            font-weight: 570 !important;
            padding: 0.22rem 0.52rem !important;
            box-shadow: none !important;
            transition: background 160ms ease, border-color 160ms ease, color 160ms ease !important;
        }

        .stButton > button p,
        .stDownloadButton > button p {
            margin: 0 !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            letter-spacing: var(--track-ui) !important;
            font-weight: 560 !important;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--line-strong) !important;
            background: var(--bg-hover) !important;
            color: var(--text) !important;
        }

        .stButton > button[kind="primary"] {
            background: rgba(124, 102, 255, 0.12) !important;
            color: #efecff !important;
            border-color: rgba(124, 102, 255, 0.22) !important;
        }

        [data-baseweb="button-group"] {
            gap: 0.22rem !important;
        }

        [data-baseweb="button-group"] button {
            min-height: 28px !important;
            border-radius: 9px !important;
            border: 1px solid rgba(255,255,255,0.06) !important;
            background: rgba(255,255,255,0.01) !important;
            color: var(--text-secondary) !important;
            padding: 0.18rem 0.5rem !important;
            box-shadow: none !important;
        }

        [data-baseweb="button-group"] button p,
        [data-baseweb="button-group"] button span {
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            letter-spacing: var(--track-ui) !important;
            font-weight: 560 !important;
        }

        [data-baseweb="button-group"] button[aria-pressed="true"] {
            border-color: rgba(124, 102, 255, 0.28) !important;
            background: rgba(124, 102, 255, 0.14) !important;
            color: var(--text) !important;
        }

        section[data-testid="stSidebar"] .element-container:has(.stButton) {
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
            margin: 0 0 0.22rem !important;
        }

        section[data-testid="stSidebar"] .stButton > button,
        section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
        section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
            width: 34px !important;
            min-width: 34px !important;
            justify-content: center !important;
            min-height: 34px !important;
            padding: 0 !important;
            margin: 0 auto !important;
            border-radius: 10px !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            color: var(--text-secondary) !important;
            box-shadow: none !important;
            position: relative !important;
            font-size: 0 !important;
        }

        section[data-testid="stSidebar"] .stButton {
            width: auto !important;
            display: block !important;
            margin: 0 !important;
        }

        section[data-testid="stSidebar"] .stButton > button:hover,
        section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
        section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover {
            background: rgba(255,255,255,0.035) !important;
            border-color: rgba(255,255,255,0.04) !important;
            color: var(--text) !important;
        }

        section[data-testid="stSidebar"] .stButton > button[kind="primary"],
        section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
            background: rgba(124, 102, 255, 0.12) !important;
            border-color: rgba(124, 102, 255, 0.16) !important;
            color: var(--text) !important;
            box-shadow: inset 1px 0 0 var(--accent), 0 0 0 1px rgba(124,102,255,0.04) !important;
        }

        section[data-testid="stSidebar"] .stButton button [data-testid="stButtonIcon"] {
            display: grid !important;
            place-items: center !important;
            margin: 0 !important;
            color: currentColor !important;
        }

        section[data-testid="stSidebar"] .stButton button [data-testid="stButtonIcon"] span {
            font-size: 0.92rem !important;
            line-height: 1 !important;
        }

        section[data-testid="stSidebar"] button [data-testid="stIconMaterial"] {
            font-size: 15px !important;
            line-height: 1 !important;
            color: currentColor !important;
            font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24 !important;
        }

        section[data-testid="stSidebar"] .stButton:last-of-type {
            margin-bottom: 0 !important;
        }

        section[data-testid="stSidebar"] .stButton button p {
            display: none !important;
        }

        .stRadio [role="radiogroup"] {
            gap: 0.1rem !important;
        }

        .stRadio [role="radiogroup"] > div {
            display: flex !important;
            align-items: center !important;
            gap: 0.28rem !important;
            padding: 0.22rem 0.26rem !important;
            border-radius: 8px !important;
            border: 1px solid transparent !important;
            background: transparent !important;
            transition: background 160ms ease, border-color 160ms ease !important;
            position: relative !important;
        }

        .stRadio [role="radiogroup"] > div:hover {
            background: rgba(255,255,255,0.02) !important;
        }

        .stRadio [role="radiogroup"] > div [role="radio"],
        .stRadio [role="radiogroup"] [role="radio"],
        .stRadio svg,
        .stRadio input[type="radio"] {
            display: none !important;
            opacity: 0 !important;
            width: 0 !important;
            min-width: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .stRadio label[data-baseweb="radio"] > div:first-child {
            display: none !important;
        }

        .stRadio [role="radiogroup"] > div:has([aria-checked="true"]) {
            background: rgba(255,255,255,0.02) !important;
            border-color: transparent !important;
            box-shadow: inset 2px 0 0 var(--accent) !important;
        }

        .stRadio [role="radiogroup"] > div p {
            margin: 0 !important;
            font-size: var(--type-ui) !important;
            line-height: var(--lh-ui) !important;
            letter-spacing: var(--track-ui) !important;
            color: var(--text-secondary) !important;
        }

        .stRadio [role="radiogroup"] > div:has([aria-checked="true"]) p {
            color: var(--text) !important;
            font-weight: 560 !important;
        }

        [data-testid="stDataFrame"] {
            overflow: hidden;
            border-radius: 12px !important;
            border: 1px solid var(--line) !important;
            background: rgba(255,255,255,0.02) !important;
            box-shadow: none !important;
        }

        div[data-testid="stMetric"] {
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            background: var(--bg-pane-alt) !important;
            box-shadow: none !important;
            padding: 0.66rem 0.72rem !important;
        }

        [data-testid="stMetricLabel"] {
            color: var(--text-muted) !important;
            font-size: var(--type-kicker) !important;
            line-height: var(--lh-kicker) !important;
            letter-spacing: var(--track-kicker) !important;
            text-transform: uppercase !important;
            font-weight: 650 !important;
        }

        [data-testid="stMetricValue"] {
            color: var(--text) !important;
            font-size: var(--type-title-sm) !important;
            line-height: var(--lh-title-sm) !important;
            font-weight: 610 !important;
            letter-spacing: var(--track-title) !important;
            font-variant-numeric: tabular-nums !important;
        }

        [data-testid="stMetricDelta"] {
            color: var(--text-secondary) !important;
            font-size: var(--type-meta) !important;
            line-height: var(--lh-meta) !important;
            letter-spacing: var(--track-ui) !important;
        }

        div[data-testid="stPlotlyChart"] {
            border: 1px solid rgba(255,255,255,0.042);
            border-radius: 12px;
            background: linear-gradient(180deg, rgba(255,255,255,0.012), rgba(255,255,255,0.004));
            box-shadow: none;
            padding: 0.08rem 0.08rem 0;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            margin-bottom: 0.42rem;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] > div {
            border: 1px solid rgba(255,255,255,0.042) !important;
            border-radius: 12px !important;
            background: linear-gradient(180deg, rgba(255,255,255,0.014), rgba(255,255,255,0.006)) !important;
            padding: 0.56rem 0.6rem !important;
        }

        .stApp [data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"]:first-child > div {
            background: linear-gradient(180deg, rgba(255,255,255,0.016), rgba(255,255,255,0.007)) !important;
        }

        .divider {
            height: 1px;
            background: var(--line);
            margin: 0.9rem 0;
        }

        ::selection {
            background: rgba(124, 102, 255, 0.25);
            color: #ffffff;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_terminal_banner(title: str, subtitle: str, badges: Optional[List[str]] = None) -> None:
    badges_markup = "".join(f'<span class="badge">{html.escape(item)}</span>' for item in badges or [])
    st.markdown(
        f"""
        <div class="terminal-banner">
            <div class="terminal-banner-top">
                <div class="terminal-title">{html.escape(title)}</div>
                <div class="terminal-subtitle">{html.escape(subtitle)}</div>
            </div>
            <div class="badge-row">{badges_markup}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_block(eyebrow: str, title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="hero-block">
            <div class="eyebrow">{html.escape(eyebrow)}</div>
            <div class="hero-title">{html.escape(title)}</div>
            <p class="hero-copy">{html.escape(copy)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_strip(items: List[Dict[str, str]]) -> None:
    cards = []
    for item in items:
        cards.append(
            (
                f'<div class="metric-card">'
                f'<span class="metric-label">{html.escape(item["label"])}</span>'
                f'<span class="metric-value">{html.escape(item["value"])}</span>'
                f'<span class="metric-meta">{html.escape(item.get("meta", ""))}</span>'
                f"</div>"
            )
        )
    st.markdown('<div class="metric-strip"><div class="metric-grid">' + "".join(cards) + "</div></div>", unsafe_allow_html=True)


def render_context_stats(items: List[Dict[str, str]]) -> None:
    cards = []
    for item in items:
        cards.append(
            (
                f'<div class="context-stat">'
                f'<span class="context-label">{html.escape(item["label"])}</span>'
                f'<span class="context-value">{html.escape(item["value"])}</span>'
                f'<span class="context-meta">{html.escape(item.get("meta", ""))}</span>'
                f"</div>"
            )
        )
    st.markdown('<div class="context-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def render_surface_intro(title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="surface">
            <div class="surface-title">{html.escape(title)}</div>
            <div class="surface-copy">{html.escape(copy)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_inspector_shell(kicker: str, title: str, meta: str) -> None:
    st.markdown(
        f"""
        <div class="inspector-card">
            <div class="inspector-kicker">{html.escape(kicker)}</div>
            <div class="inspector-title">{html.escape(title)}</div>
            <div class="inspector-meta">{html.escape(meta)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_console_shell(title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="console-shell">
            <div class="console-frame">
                <div class="console-title">{html.escape(title)}</div>
                <div class="console-copy">{html.escape(copy)}</div>
        """,
        unsafe_allow_html=True,
    )


def close_console_shell() -> None:
    st.markdown("</div></div>", unsafe_allow_html=True)


def open_scroll_shell(class_name: str) -> None:
    st.markdown(f'<div class="{html.escape(class_name)}">', unsafe_allow_html=True)


def close_scroll_shell() -> None:
    st.markdown("</div>", unsafe_allow_html=True)
