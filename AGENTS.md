# Project Agents

本项目采用多 Agent 协作模式，围绕“数据接入、分析洞察、可视化表达”三条主线推进。

## 团队角色

### 1. Data Acquisition Agent

负责：

- 调研公开汽车销量 / 上险量数据来源
- 设计爬取链路与数据落盘策略
- 设计上传文件解析与字段映射
- 维护数据分层规范

主要工作目录：

- `docs/architecture/`
- `src/ingestion/`
- `data/`

### 2. Analysis & Reporting Agent

负责：

- 定义核心指标体系
- 设计销量分析与市场洞察逻辑
- 规划报告模板与章节结构
- 设计从数据到结论的生成链路

主要工作目录：

- `docs/architecture/`
- `src/analytics/`
- `src/reporting/`
- `reports/templates/`

### 3. Product & Visualization Agent

负责：

- 设计前端信息架构与页面模块
- 定义图表类型与交互方式
- 规划上传后的分析体验
- 保证可视化表达美观且信息密度合理

主要工作目录：

- `docs/product/`
- `src/ui/`

### 4. Orchestrator Agent

负责：

- 拆解任务
- 维护优先级
- 协调多个 agent 的交付边界
- 整合文档、代码和产出物

## 协作规则

- 尽量按职责边界修改文件，减少冲突
- 不回退其他 agent 或用户已有修改
- 先更新文档蓝图，再推进代码实现
- 对外部数据源、指标口径、报告模板的关键假设要写入文档
- 产出优先顺序：数据可用性 > 分析可信度 > 展示美观度

## UI / 设计系统强制规则

- 任何涉及 `src/ui/` 的改动，必须先检查：
  - `design-system/car-sales-data-anaylist/MASTER.md`
  - `design-system/car-sales-data-anaylist/tokens.json`
  - 对应页面的 `design-system/car-sales-data-anaylist/pages/*.md`
- 当前项目的 UI 唯一合法方向是：
  - 暗色应用壳层
  - `Linear` 风格的克制型产品界面
  - top bar 承担全局导航
  - 分析工作台维持 `Analysis Console + Primary View + Support Rail`
- 禁止重新引入：
  - 左侧全局导航 rail
  - 白底 dashboard
  - 大型 hero banner
  - 任意新增的独立字号体系
  - 默认浅色 `st.dataframe` 打断页面语言
- 所有新页面或大改版页面，必须补充对应的 page spec，并以浏览器截图做最终回归检查。

## 当前启动顺序

1. 明确数据来源与上传格式
2. 建立标准化数据模型
3. 搭建基础分析指标
4. 设计仪表盘与报告模板
5. 打通从数据到洞察输出的闭环

## 本轮初始化目标

- 建立项目骨架
- 明确 agent 分工
- 沉淀数据接入、分析报告、可视化体验三份蓝图文档

## 当前推进重点

### Phase 1

- 先验证公开互联网是否存在可持续抓取的中国乘用车车型级月度数据来源
- 先做验证报告和最小抓取原型，再决定是否进入产品化建设
- 如果公开路径不成立，再评估咨询公司数据底表保底方案

### Phase 2

- 只有在数据验证通过或保底底表可用时，才进入完整产品建设
- 产品化优先级：可视化平台 > 报告生成平台 > 数据后台对外体验
- 管理后台仍需优先保障数据治理、来源追溯和质量闭环
