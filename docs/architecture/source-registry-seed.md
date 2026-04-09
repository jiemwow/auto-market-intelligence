# Source Registry Seed

用于登记汽车销量 / 上险量来源，帮助后续管理抓取链路、可信度和更新频率。

## 推荐字段

| 字段 | 说明 |
| --- | --- |
| source_id | 来源唯一标识 |
| source_name | 来源名称 |
| source_type | 来源类型，如 OEM、协会、媒体、代理数据 |
| metric_family | 指标族，如销量、上险量、排名 |
| region_scope | 区域范围，如全国、省份、城市 |
| url | 入口地址 |
| access_method | 获取方式，如静态抓取、文件下载、浏览器自动化 |
| refresh_cadence | 更新频率，如每日、每周、每月 |
| trust_level | 可信度等级，如 high / medium / low |
| parser_owner | 负责人 |
| parser_status | 解析状态，如 planned / active / broken |
| notes | 备注 |

## 当前候选来源初版

以下记录基于 2026-04-05 的第一轮来源调研，属于“候选来源注册表初版”，用于后续阶段一验证推进。

| source_id | source_name | source_type | metric_family | region_scope | url | access_method | refresh_cadence | trust_level | parser_owner | parser_status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SRC-001 | 车主手册乘用车销量榜 | media_aggregator | sales_volume | national | https://www.icauto.com.cn/rank/rank_949.html | static_fetch | monthly | medium | data-agent | active | 已完成 Top500 大规模抓取验证，当前可稳定提供 500 个车型入口，并作为逐月历史销量链路的榜单起点，但非官方来源 |
| SRC-002 | 车主手册车型详情页 | media_aggregator | sales_volume | national | https://www.icauto.com.cn/rank/car_1692.html | static_fetch | monthly | medium | data-agent | active | 已完成 Top500 详情页验证，逐月历史销量表批量抓取成功，当前累计得到 18000 行月度记录、0 失败 |
| SRC-003 | NE时代公开注册库 / 预览层 | industry_database | insurance_volume,ranking | national | https://ne-time.cn/web/insurance/preview | browser_cdp + public_api | monthly | medium | data-agent | active | 已验证公开接口 `/web/insurance/groups` 与 `/web/insurance/data_preview` 可用；当前月可见 `1897` 个车型候选值、`752` 个非零上险车型，并已证明可按 `vehicle + begin/end` 获取单车型逐月上险量。深层 `datagrid` / `datatools` 仍受登录限制，批量抓取存在节流，需要低并发与断点续跑 |
| SRC-004 | MarkLines 中国新车销量页 | industry_database | sales_volume | national | https://www.marklines.com/cn/statistics/flash_sales/automotive-sales-in-china-by-month | static_fetch | monthly | high | data-agent | candidate | 当前脚本检查可返回页面，且标题显示支持品牌/车型/车种维度；但页面出现登录/注册/会员提示，说明可达性与可提取性仍需继续验证 |
| SRC-005 | 中国汽车流通协会零售销量排名快报 | association | sales_volume | national | https://www.cada.cn/Trends/info_91_9445.html | image_ocr | monthly | high | data-agent | candidate | 官方可信度高，但正文核心排名以图片形式出现，解析成本和持续维护成本偏高，更适合作为校验源或补充源 |
| SRC-006 | User Upload Template | user_upload | mixed_metrics | custom | local_upload | file_upload | ad_hoc | medium | ops-agent | active | 用户上传入口，不代表单一外部来源 |

## 使用原则

- 同一个来源可以有多个 `metric_family`
- `trust_level` 反映可信度，不等于可用性
- 一旦 parser 上线，需要补充字段口径和异常记录
- `parser_status` 建议使用：`candidate`、`planned`、`active`、`blocked`、`broken`
