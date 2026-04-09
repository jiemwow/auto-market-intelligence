# 中国乘用车双口径市场洞察简报

日期：`2026-04-06`

## 1. 执行摘要

- 当前已经形成一套可用于分析的双口径数据底座，统一车型数 `916`，月度事实行数 `25,196`。
- 销量主来源为 `车主手册`，累计车型 `572`；上险量主来源为 `NE时代` 活跃车型层，累计车型 `752`。
- 当前双源映射中，高置信匹配 `400` 条（`exact + normalized_exact + stripped_exact`），低量模糊匹配 `8` 条，整体映射已足够支撑第一版分析看板与月报。
- 候选层抽样显示，`NE时代 groups` 非活跃候选车型历史命中率约 `19.0%`，说明继续扩展有价值，但更适合作为覆盖率增强工程，而不是当前最高优先级。

## 2. 核心规模与时点

- 最新销量月份：`2025-12`，当月销量汇总 `1,781,221`。
- 最新上险月份：`2026-02`，当月上险量汇总 `1,122,935`。
- 最新双口径重叠月份：`2025-12`，重叠车型 `407` 个，销量 `1,527,054`，上险量 `1,484,072`。
- 双口径重叠月份环比：销量 `-13.82%`，上险量 `-25.92%`。

## 3. 品牌格局观察

- 在双口径重叠月份 `(2025-12)`，头部品牌仍由比亚迪、大众、丰田、特斯拉主导，且比亚迪与大众显著领先。
- 比亚迪：sales_volume 200,277，registration_volume 138,921，combined_metric 339,198
- 大众：sales_volume 163,200，registration_volume 156,270，combined_metric 319,470
- 丰田：sales_volume 135,251，registration_volume 97,627，combined_metric 232,878
- 特斯拉：sales_volume 93,843，registration_volume 93,089，combined_metric 186,932
- 吉利汽车：sales_volume 91,003，registration_volume 58,878，combined_metric 149,881
- 本田：sales_volume 65,039，registration_volume 58,004，combined_metric 123,043
- 鸿蒙智行：sales_volume 54,122，registration_volume 55,953，combined_metric 110,075
- 奥迪：sales_volume 52,760，registration_volume 51,641，combined_metric 104,401

- 在最新上险月份 `(2026-02)`，大众、丰田、吉利汽车、奇瑞、特斯拉位于第一梯队，说明合资品牌在上险口径中的存在感仍然很强。
- 大众：registration_volume 118,682
- 丰田：registration_volume 67,490
- 吉利汽车：registration_volume 45,256
- 奇瑞：registration_volume 38,376
- 特斯拉：registration_volume 37,898
- 日产：registration_volume 36,089
- 比亚迪：registration_volume 33,642
- 宝马：registration_volume 28,227

## 4. 厂商与车型观察

- 双口径重叠月份下，头部厂商以比亚迪、特斯拉中国、上汽大众、一汽-大众、吉利汽车为核心。
- 比亚迪：sales_volume 200,277，registration_volume 138,921，combined_metric 339,198
- 特斯拉中国：sales_volume 93,843，registration_volume 93,089，combined_metric 186,932
- 上汽大众：sales_volume 88,758，registration_volume 83,007，combined_metric 171,765
- 一汽-大众：sales_volume 74,452，registration_volume 73,272，combined_metric 147,724
- 吉利汽车：sales_volume 60,042，registration_volume 70,718，combined_metric 130,760
- 奇瑞汽车：sales_volume 68,847，registration_volume 58,378，combined_metric 127,225
- 一汽丰田：sales_volume 73,844，registration_volume 44,904，combined_metric 118,748
- 广汽丰田：sales_volume 61,425，registration_volume 52,844，combined_metric 114,269

- 最新上险车型排名显示，`2026-02` 的高热车型以 Model Y、轩逸、朗逸、帕萨特、速腾等为代表；同时也出现小米YU7、理想i6、博越L 等目前仅出现在上险侧的新车型或未映射车型。
- 小米YU7：registration_volume 20,097
- 理想i6：registration_volume 16,007
- 博越L：registration_volume 14,293
- 逸动：registration_volume 12,421
- 星愿：registration_volume 11,910
- 方程豹钛7：registration_volume 11,068

## 5. 双口径差异观察

- 销量显著高于上险量的车型，通常值得优先检查渠道压库、终端交付节奏或映射差异。
- 逸动PLUS（长安）：销量 15,732，上险量 371，差值 15,361
- 卡罗拉锐放（丰田）：销量 22,956，上险量 12,062，差值 10,894
- 宏光MINI（五菱）：销量 29,365，上险量 19,096，差值 10,269
- 昂科威（别克）：销量 10,867，上险量 622，差值 10,245
- 博越（吉利汽车）：销量 13,828，上险量 7,621，差值 6,207
- 英仕派（本田）：销量 5,631，上险量 6，差值 5,625
- 亚洲龙（丰田）：销量 15,252，上险量 10,454，差值 4,798
- 捷途X70（捷途）：销量 4,561，上险量 2，差值 4,559

- 上险量显著高于销量的车型，更适合作为重点复核对象，可能涉及来源口径差异、车型代际混合、或销量抓取覆盖不足。
- 星越L（吉利汽车）：销量 6,508，上险量 17,835，差值 -11,327
- 坦克400（坦克）：销量 531，上险量 6,611，差值 -6,080
- 星瑞（吉利汽车）：销量 8,287，上险量 14,362，差值 -6,075
- 五菱宏光（五菱）：销量 86，上险量 6,124，差值 -6,038
- 别克GL8（别克）：销量 3,852，上险量 9,431，差值 -5,579
- 红旗H5（红旗）：销量 14,989，上险量 20,200，差值 -5,211
- 坦克500（坦克）：销量 190，上险量 5,039，差值 -4,849
- 红旗HS3（红旗）：销量 821，上险量 5,442，差值 -4,621

## 6. 候选层扩展结论

- 本轮对 `NE时代 groups` 非活跃候选车型抽样 `200` 个，最终成功返回 `200` 个，仍有 `0` 个未决错误。
- 其中有历史上险记录的车型 `38` 个，占样本 `19.0%`；无历史或近乎无历史的车型 `162` 个。
- 说明 `1897` 候选层并非空壳，里面确实包含历史车型与低销量长尾，但命中率明显低于活跃车型层，不适合作为当前主线抓取任务。

样本中较值得保留追踪的候选车型包括：
- iCAR 03：11,890，覆盖 2025-01 至 2026-01
- 几何G6：8,303，覆盖 2025-01 至 2026-01
- 传祺GM8：4,035，覆盖 2025-01 至 2026-01
- 东风小康K07：495，覆盖 2025-01 至 2025-06
- 北京BJ80：144，覆盖 2025-01 至 2026-01
- MG ONE：128，覆盖 2025-01 至 2026-01
- 传祺GA6：100，覆盖 2025-02 至 2025-12
- 凌宝COCO：59，覆盖 2025-01 至 2026-01
- 几何C：50，覆盖 2025-01 至 2026-01
- Mustang Mach-E：45，覆盖 2025-01 至 2025-11

## 7. 下一步建议

- 先基于现有 `916` 车型双口径底表推进仪表盘与月报模板，而不是继续无限制扩抓长尾。
- 优先复核 `fuzzy` 与高风险映射清单，降低车型混配风险。
- 对 `registration_only` 的高热新车型建立专项补维表，补齐品牌、厂商、能源形式和上市时间。
- 将 `NE时代 groups` 候选层拆成两段推进：先冲高价值候选，再做低价值历史长尾归档。

## 8. 产物引用

- `data/processed/integrated_dual_metric/dual_metric_monthly_fact.csv`
- `data/processed/integrated_dual_metric/model_master.csv`
- `data/marts/dual_metric/latest_summary.json`
- `data/processed/ne_time_candidate_sample/summary_final.json`
