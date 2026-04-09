# Car Sales Data Anaylist

一个面向汽车销量数据的分析项目骨架，目标是把两类数据入口统一起来：

- 自主爬取的汽车销量 / 上险量数据
- 用户上传的 CSV / XLSX 销量数据

在此基础上，项目将逐步支持以下输出：

- 美观的数据可视化仪表盘
- 销量分析报告
- 市场洞察报告

## 项目目标

这个项目会围绕三条主线推进：

1. 数据接入：抓取公开来源数据，或接收用户上传文件
2. 数据标准化：统一品牌、车型、时间粒度、地区、销量口径
3. 分析与表达：生成图表、看板和结构化报告

## 目录结构

```text
.
├── AGENTS.md
├── README.md
├── config/
├── data/
│   ├── processed/
│   ├── raw/
│   ├── staging/
│   └── uploads/
├── docs/
│   ├── agents/
│   ├── architecture/
│   └── product/
├── reports/
│   ├── generated/
│   └── templates/
├── scripts/
├── src/
│   ├── analytics/
│   ├── common/
│   ├── ingestion/
│   ├── reporting/
│   └── ui/
├── tests/
└── pyproject.toml
```

## 推荐工作流

1. 把原始抓取数据放入 `data/raw/`
2. 把用户上传文件放入 `data/uploads/`
3. 在 `src/ingestion/` 中完成抽取、清洗、标准化
4. 在 `src/analytics/` 中完成指标计算与洞察逻辑
5. 在 `src/ui/` 中构建可视化体验
6. 在 `src/reporting/` 中生成销量分析报告和市场洞察报告

## 第一阶段建议

- 优先支持月度销量和上险量两类核心数据
- 先统一品牌、车型、时间、地区四个维度
- 优先完成可视化 MVP，而不是一开始就做复杂预测模型
- 报告先做模板化输出，再逐步补充自动洞察生成

## 核心文档

- `AGENTS.md`：项目内 agent 团队与协作规则
- `docs/architecture/`：数据、分析、报告方向的蓝图
- `docs/product/`：产品与可视化体验设计
- `docs/prd/`：阶段一验证 PRD、阶段二产品 PRD、项目路线图
- `docs/superpowers/specs/`：基于需求讨论沉淀的总设计说明
- `design-system/car-sales-data-anaylist/`：当前 UI 设计系统、视觉 token 与页面级规范

## 当前可运行界面

当前已经落下第一版本地分析终端，主入口是：

- `src/ui/dashboard_app.py`

配套生成的 UI 专用 mart 在：

- `data/marts/workbench/model_master_enriched.csv`
- `data/marts/workbench/monthly_fact_enriched.csv`
- `data/marts/workbench/summary.json`

### 已实现的工作面

- `分析工作台`
  - 左侧分析控制台
  - 单层条件逻辑组
  - 模板模式与自由配置
  - 气泡图 / 排行 / 树状图 / 趋势图
  - 右侧检查器
- `洞察首页`
- `车型档案`
- `报告中心`
- `数据健康`

### 当前视觉系统

当前项目已经固化一套可复用的 UI 设计规范，后续所有界面改动都应遵守：

- `design-system/car-sales-data-anaylist/MASTER.md`
- `design-system/car-sales-data-anaylist/tokens.json`
- `design-system/car-sales-data-anaylist/pages/`

当前视觉方向是：

- 暗色应用壳层
- `Linear` 风格的克制型产品界面
- top bar 全局导航
- 工作台三栏结构
- 统一字号与暗色表格体系

### 一键启动

```bash
bash scripts/run_dashboard.sh
```

默认会：

1. 检查并创建本地 `.venv`
2. 安装界面依赖
3. 重建工作台专用 mart
4. 启动 Streamlit 界面

默认端口是 `8510`，如果需要也可以改成：

```bash
bash scripts/run_dashboard.sh 8511
```

### 直接运行

如果依赖已经装好，也可以手动执行：

```bash
.venv/bin/python scripts/build_workbench_marts.py
.venv/bin/streamlit run src/ui/dashboard_app.py --server.port 8510
```

## 后续可扩展方向

- 多来源汽车行业站点爬取
- 上险量与销量交叉验证
- 品牌 / 车型 / 能源类型对比分析
- 自动生成 Word / PDF 市场洞察报告
- 异常波动检测与原因提示
