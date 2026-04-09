# Car Sales Analysis Terminal Visual System

> Source of truth for all future UI work in this project.
> If a page override exists in `design-system/car-sales-data-anaylist/pages/`, it supplements this file rather than replacing it.

## Product Character

- Visual reference: `Linear` style dark application shell, but adapted for an automotive market analysis terminal.
- Tone: precise, restrained, productized, data-heavy, dark, professional.
- Avoid: white dashboards, colorful BI cards, oversized hero blocks, decorative gradients, mixed visual languages, ad-hoc typography.

## Non-Negotiable Layout Rules

### Global Shell

- The app uses a dark app shell, not a landing page layout.
- The page top must use a single flat `top bar`.
- Do not reintroduce a left global navigation rail.
- Global navigation lives inside the top bar as equal-width icon buttons.
- The page body should start immediately below the top bar divider with minimal top padding.

### Workbench Page

- Three-column structure:
  - `Analysis Console`
  - `Primary View`
  - `Support Rail`
- `Primary View` must remain the visual center.
- `Analysis Console` and `Support Rail` are utility panes, not dominant content blocks.
- Scrolling should remain separated between major panes whenever possible.

### Secondary Pages

- `洞察首页`、`车型档案`、`报告中心`、`数据健康` must follow the same shell:
  - top bar
  - main content stage
  - optional support rail
- Do not revert those pages to old hero/card/dashboard layouts.

## Color System

Use the values below as the canonical palette.

| Token | Value | Purpose |
|---|---:|---|
| `--bg-shell` | `#0d0e13` | outer chrome |
| `--bg-app` | `#101116` | main app background |
| `--bg-pane` | `#13161d` | standard pane |
| `--bg-pane-alt` | `#171b23` | raised pane |
| `--bg-hover` | `#1c212b` | hover state |
| `--bg-selected` | `#1e2430` | selected nav/background |
| `--line` | `#202530` | standard divider |
| `--line-strong` | `#2d3442` | stronger dividers |
| `--text` | `#eef1f7` | primary text |
| `--text-secondary` | `#a8afbe` | secondary text |
| `--text-muted` | `#788094` | quiet metadata |
| `--accent` | `#7b6ef6` | primary brand accent |
| `--accent-strong` | `#8b7fff` | active highlight |
| `--accent-soft` | `rgba(123, 110, 246, 0.14)` | soft active fill |
| `--success` | `#43c18b` | positive state |
| `--warning` | `#f3a63b` | warning |
| `--danger` | `#f06d7c` | destructive / alert |

### Color Rules

- Purple is only for navigation active state, focus, and selected emphasis.
- Charts should use a restrained sequence rooted in purple, blue, teal, amber, and neutral steel.
- White backgrounds are forbidden in the app shell.
- Any new component must be visually compatible with `dashboard_theme.py`.

## Typography System

Typography must use a single system scale. No local one-off sizes.

### Font Families

- UI font:
  - `"SF Pro Text", "SF Pro Display", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Helvetica Neue", Arial, sans-serif`
- Mono font:
  - `"SF Mono", "JetBrains Mono", "IBM Plex Mono", Menlo, monospace`

### Type Tokens

| Token | Size | Line Height | Usage |
|---|---:|---:|---|
| `--type-kicker` | `10px` | `12px` | overlines, section labels |
| `--type-meta` | `11px` | `15px` | metadata, helper copy |
| `--type-ui` | `12px` | `16px` | control labels, control values |
| `--type-stat` | `13px` | `16px` | compact metric values |
| `--type-title-sm` | `14px` | `17px` | top bar title, small section titles |
| `--type-title-lg` | `20px` | `24px` | primary view page title |

### Tracking Rules

- Kicker labels use uppercase with wide tracking.
- Body and control text use normal tracking.
- Major titles use slightly negative tracking.
- Do not mix arbitrary bold weights or local font sizes.

## Component Rules

### Top Bar

- Flat, full-width, visually quiet.
- Three regions:
  - current page title + subtitle
  - global nav
  - compact badges
- No banner box, no hero card, no large vertical padding.

### Navigation Buttons

- Equal width.
- Icon + text.
- Same height, same radius, same internal gap.
- Active state may use purple tint and subtle inset accent.
- Do not style each button independently.

### Analysis Console

- Narrower than the main stage.
- Uses small, dense, vertically aligned controls.
- Section boundaries should be defined by light dividers, not heavy cards.
- Avoid oversized labels and large empty vertical gaps.

### Metrics / Context Stats

- Compact.
- Quiet.
- Used as supporting context, not the page hero.
- On secondary pages, prefer context stats over large KPI cards.

### Tables

- Small and medium tables should use the project’s dark HTML table style.
- Avoid default white `st.dataframe` unless interaction absolutely requires it.

### Charts

- Must sit on the dark pane language.
- Gridlines stay subtle.
- Axis labels and legends use subdued text colors.
- The chart itself must remain the dominant object in the `Primary View`.

## Page Consistency Rules

Every page must answer these questions the same way:

1. Where is the current page identified?
   - In the top bar.
2. Where is the main content title?
   - At the beginning of the primary stage.
3. Where do supporting stats live?
   - Immediately after the page intro, compact and aligned.
4. Where does supporting navigation/context live?
   - In the right support rail, not floating randomly.

## Anti-Patterns

- Do not introduce light theme sections inside the dark shell.
- Do not reintroduce large hero banners.
- Do not create page-specific typography scales.
- Do not use default Streamlit sidebar navigation.
- Do not use mixed card languages on the same page.
- Do not add bright saturated colors outside the approved tokens.

## Implementation Contract

All future UI edits must update or respect:

- `src/ui/dashboard_theme.py`
- `src/ui/dashboard_app.py`
- this design-system directory

If a new page or major module is added:

1. add or update its page spec under `design-system/car-sales-data-anaylist/pages/`
2. keep typography on the shared token scale
3. validate the result with browser screenshots before declaring it done

## Review Checklist

Before any UI change is considered complete:

- [ ] top bar remains the dominant chrome
- [ ] no unexpected top padding has reappeared
- [ ] typography only uses approved token levels
- [ ] nav items are visually aligned and equal-width
- [ ] controls are vertically centered
- [ ] no white default tables or default widget chrome break the shell
- [ ] screenshots were checked on the changed page(s)
