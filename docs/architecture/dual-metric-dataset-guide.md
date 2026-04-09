# 双口径整合底表说明

日期：`2026-04-06`

## 产物位置

目录：

- `data/processed/integrated_dual_metric`

核心文件：

- `model_name_mapping.csv`
- `model_master.csv`
- `dual_metric_monthly_fact.csv`
- `summary.json`
- `ne_time_groups_candidate_only.csv`

配套分析与补维产物：

- `data/marts/dual_metric/latest_summary.json`
- `data/marts/dual_metric/latest_model_snapshot.csv`
- `data/marts/dual_metric/dual_gap_latest.csv`
- `data/processed/enrichment_queues/registration_only_priority_enrichment.csv`
- `data/processed/ne_time_candidate_sample/summary_final.json`

## 1. 车型名标准化映射表

文件：

- `model_name_mapping.csv`

用途：

- 把 `车主手册` 与 `NE时代` 的车型名映射到统一 `canonical_model_name`
- 为后续车型主键体系、报表透视、跨来源聚合打基础

当前映射结果：

- `exact`: `369`
- `normalized_exact`: `21`
- `stripped_exact`: `10`
- `fuzzy`: `8`
- `icauto_only`: `164`
- `ne_only`: `344`

说明：

- `normalized_exact` 主要覆盖空格、大小写、品牌英文写法差异
- `stripped_exact` 主要覆盖品牌前缀差异，例如 `捷途旅行者 -> 旅行者`
- `fuzzy` 只作为辅助，目前数量控制得比较小，避免误配

## 2. 模型主数据表

文件：

- `model_master.csv`

用途：

- 以 `canonical_model_name` 为主键，汇总车型层面的可用元信息
- 保留了：
  - `icauto_model_name`
  - `ne_model_name`
  - `mapping_method`
  - `brand_name`
  - `manufacturer_name`
  - `vehicle_type_text`
  - `body_structure_text`
  - `guide_price_text`
  - `ne_total_registration_volume`

## 3. 双口径整合月度底表

文件：

- `dual_metric_monthly_fact.csv`

用途：

- 统一输出每个车型、每个月的：
  - 销量 `sales_volume`
  - 上险量 `registration_volume`
- 支持之后直接做：
  - 车型趋势图
  - 销量 / 上险量偏差对比
  - 品牌 / 厂商 /车身形式透视
  - 管理层摘要与市场洞察报告

关键字段：

- `canonical_model_name`
- `period`
- `sales_volume`
- `registration_volume`
- `source_presence`

`source_presence` 说明：

- `dual`: 当月同时有销量和上险量
- `sales_only`: 只有销量
- `registration_only`: 只有上险量

## 4. 当前整合规模

- `车主手册` 模型数：`572`
- `NE时代` 活跃模型数：`752`
- 双源整合后统一模型数：`916`
- 双口径月度事实表总行数：`25196`

## 5. 当前局限

- 车型名标准化仍然不是最终版，尤其是：
  - 品牌前缀差异
  - 英文 / 中文大小写差异
  - `PLUS / Pro / GT` 等尾缀差异
  - 厂商前缀差异
- `车主手册` 目前仍偏向销量视角
- `NE时代` 当前完成的是“活跃车型层”，还未扩到 `groups` 的全部 `1897` 候选车型

## 6. 下一步最值得做的事

- 对 `model_name_mapping.csv` 做一轮人工复核，重点检查 `fuzzy` 与 `stripped_exact`
- 在 `model_master.csv` 里加入更多稳定字段，例如能源形式、尺寸、轴距、上市时间
- 视业务优先级决定是否继续推进 `ne_time_groups_candidate_only.csv` 的 `1145` 个候选车型

## 7. 已新增的分析层与补维层

### 7.1 分析 marts

目录：

- `data/marts/dual_metric`

用途：

- 直接为仪表盘、月报、市场洞察报告提供可消费数据
- 已拆出：
  - 月度总览 `monthly_overview.csv`
  - 最新车型快照 `latest_model_snapshot.csv`
  - 双口径差值清单 `dual_gap_latest.csv`
  - 品牌/厂商聚合表

### 7.2 registration-only 补维队列

目录：

- `data/processed/enrichment_queues`

核心文件：

- `registration_only_priority_enrichment.csv`
- `registration_only_priority_enrichment_summary.json`

当前结论：

- `registration_only` 车型共 `344`
- 其中高优先级 `P0` 车型 `6` 个，`P1` 车型 `12` 个
- 这些车型当前品牌、厂商、车型类别字段普遍缺失，适合优先补维
