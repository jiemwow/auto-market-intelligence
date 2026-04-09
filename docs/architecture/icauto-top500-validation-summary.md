# 车主手册 Top500 月度销量验证摘要

## 1. 本轮目标

验证 `车主手册` 这条来源是否不仅能提供“最新月销量榜”，还能支持大规模的车型级逐月历史销量抓取。

## 2. 本轮结果

基于 `scripts/scrape_icauto_full.py` 对榜单前 `500` 个车型执行批量抓取后，结果如下：

- 榜单车型数：`500`
- 详情抓取成功数：`500`
- 失败数：`0`
- 逐月销量记录数：`18000`
- 每车型月度记录数：`36`
- 时间范围：`2023-01` 到 `2025-12`
- 品牌数：`99`
- 厂商数：`96`

## 3. 产物位置

### 原始处理结果

- `data/processed/icauto_top500_full/ranking_snapshot.csv`
- `data/processed/icauto_top500_full/detail_rows.csv`
- `data/processed/icauto_top500_full/monthly_long.csv`
- `data/processed/icauto_top500_full/summary.json`

### 标准化结果

- `data/processed/icauto_top500_standardized/model_dimension.csv`
- `data/processed/icauto_top500_standardized/sales_monthly_fact.csv`
- `data/processed/icauto_top500_standardized/summary.json`

## 4. 这说明了什么

### 4.1 已验证成立的能力

当前已经可以确认：

1. 榜单页可稳定提供大规模车型集合
2. 详情页可稳定提供车型属性
3. 详情页中的销量表可稳定展开为逐月长表
4. 这条来源不仅能做样例，还能扩展到至少 `500` 个车型的批量抓取

### 4.2 对项目阶段一的意义

这已经满足了“至少找到一个可持续抓取的公开来源，并能形成大规模车型级月度数据”的核心验证方向。

至少在当前环境和当前来源结构下，项目已经不再是“无米之炊”。

## 5. 仍需保持清醒的边界

这轮结果虽然已经是大规模数据，但还不能自动等同于“中国乘用车全量车型数据库”。

当前明确成立的是：

- `车主手册` 可提供 `Top500` 车型级月度销量历史

当前仍需继续验证的是：

- 是否存在超出 `Top500` 之外的长尾车型入口
- 该来源是否覆盖所有在售/曾售乘用车车型
- 是否有更高可信度或更高覆盖率的来源可用于补齐长尾

## 6. 当前结论

可以把 `车主手册` 正式视为：

- 阶段一已跑通的大规模公开来源
- 可作为当前主工作流的数据底座之一
- 后续需要与 `NE时代`、`MarkLines` 或其他来源做覆盖率对比与补齐
