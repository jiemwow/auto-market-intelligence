# Upload Validation Spec

## 目标

对用户上传的 CSV / XLSX 文件做统一校验，确保进入标准层的数据具备最基础的可分析性和可追溯性。

## 支持格式

- `.csv`
- `.xlsx`

## 建议必需字段

- `period`
- `brand`
- `model`
- `region`
- `metric_type`
- `metric_value`

## 文件级校验

- 文件格式合法
- 文件大小未超出限制
- 编码可读取
- 工作表可正常打开
- 表头存在且非空

## 字段级校验

- `period` 可解析为日期或月份
- `brand` 非空
- `model` 非空
- `metric_type` 在允许集合内
- `metric_value` 为数值

## 行级校验

- 关键字段为空时拒绝入库
- 数值为负数时标记异常
- 同一批次内重复记录进行提示
- 单位冲突时进入人工确认

## 推荐的 `metric_type`

- `sales_volume`
- `insurance_volume`
- `delivery_volume`
- `retail_volume`

## 校验输出建议

- `accepted_rows`
- `rejected_rows`
- `warning_rows`
- `detected_columns`
- `mapped_columns`
- `validation_messages`
