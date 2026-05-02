# Recommended Schema

下面是 Django + PostgreSQL 方向的最小数据库结构建议。目标不是一次性把模型做“全”，而是让第一版就具备：

- 结构化镜头主数据
- 来源与 policy 管理
- 价格时间序列
- feature extraction
- 可解释评分
- 可审计的 crawl job / log

## 设计原则

1. **事实和解释分离**：规格事实、提取特征、分数解释不要混在一张表里。
2. **source-first**：任何自动结论都应能追到 `source_items`。
3. **允许演进**：细粒度字段放在 `jsonb` 的地方要有限，只放变化大的部分。
4. **默认不存 full text**：尤其是第三方评测与 UGC。

## 1) `lenses`

用途：镜头主表，保存 canonical lens identity。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| brand | text | 品牌，如 Sony / Canon / Nikon |
| line_name | text nullable | 系列名，如 G Master / S-Line / Art |
| model_name | text | 官方主型号名 |
| normalized_name | text | 统一规范化名称，用于去重与搜索 |
| mount | text | 主卡口，如 Sony E / Canon RF |
| sensor_format | text | full-frame / APS-C / medium format / MFT |
| lens_type | text | prime / zoom / macro / teleconverter 等 |
| focal_length_label | text | 面向展示的焦段字符串 |
| max_aperture_label | text | 面向展示的最大光圈字符串 |
| release_date | date nullable | 发布日期 |
| status | text | active / discontinued / announced |
| official_msrp_amount | numeric(12,2) nullable | 官方建议价 |
| official_msrp_currency | char(3) nullable | 币种 |
| primary_official_url | text nullable | 主要官方链接 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

## 2) `lens_aliases`

用途：解决同一镜头的区域命名、中文名、简称、SKU 名称差异。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| alias_text | text | 别名原文 |
| alias_normalized | text | 规范化别名 |
| alias_type | text | official / regional / chinese / short / sku |
| locale | text nullable | 语言或地区，如 `zh-CN` / `en-US` |
| source_id | bigint fk -> sources.id nullable | 该别名来自哪个 source |
| is_searchable | boolean | 是否用于搜索召回 |
| created_at | timestamptz | 创建时间 |

## 3) `lens_specs`

用途：保存结构化 specs 事实。用 key-value 方案保持灵活性。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| spec_group | text | 如 optical / autofocus / physical / compatibility |
| spec_key | text | 如 `weight_g` / `filter_size_mm` |
| value_text | text nullable | 文本值 |
| value_numeric | numeric(14,4) nullable | 数值值 |
| value_unit | text nullable | 单位 |
| value_json | jsonb nullable | 复杂值，如变焦两端数据 |
| source_item_id | bigint fk -> source_items.id | 事实来源 |
| confidence_score | numeric(5,4) | 该 facts 的抽取置信度 |
| observed_at | timestamptz | 观察时间 |
| created_at | timestamptz | 创建时间 |

## 4) `sources`

用途：source registry，描述站点/来源本身。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| source_name | text | 来源名 |
| source_type | text | official_brand_specs / professional_reviews / retailer_price 等 |
| organization_name | text nullable | 机构名 |
| base_url | text | 站点根 URL |
| language | text nullable | 主语言 |
| region | text nullable | 地区 |
| login_required | boolean | 是否通常需要登录 |
| source_risk_level | text | low / medium / high |
| default_usage_mode | text | collect_facts / summarize_only 等 |
| active | boolean | 是否启用 |
| notes | text nullable | 备注 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

## 5) `source_policies`

用途：每个 source 的合规与采集策略配置，是 crawler 的前置约束。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| source_id | bigint fk -> sources.id | 对应 source |
| policy_version | text | 版本号，如 `v1` |
| policy_status | text | draft / approved / suspended / rejected |
| collection_mode | text | collect_facts / collect_metadata_only / summarize_only / link_only / avoid |
| robots_checked_at | timestamptz nullable | robots 审核时间 |
| robots_result | text nullable | 结果摘要 |
| tos_checked_at | timestamptz nullable | ToS 审核时间 |
| tos_result | text nullable | 结果摘要 |
| allowed_fields | jsonb | 允许保存的字段列表 |
| blocked_fields | jsonb | 禁止保存的字段列表 |
| store_raw_html | boolean | 是否允许保存 raw HTML |
| store_full_text | boolean | 是否允许保存全文 |
| store_user_content | boolean | 是否允许保存 UGC |
| pii_allowed | boolean | 是否允许保存 PII，默认应为 false |
| max_requests_per_hour | integer nullable | 最大小时频率 |
| min_interval_seconds | integer nullable | 最小抓取间隔 |
| reviewer | text nullable | 审核人 |
| review_notes | text nullable | 审核备注 |
| effective_from | date nullable | 生效日期 |
| effective_to | date nullable | 失效日期 |

## 6) `source_items`

用途：source 上的“具体条目”，例如一个产品页、一个固件公告页、一篇评测、一条价格页。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| source_id | bigint fk -> sources.id | 来源 |
| lens_id | bigint fk -> lenses.id nullable | 如果已成功归属到某镜头，可回填 |
| item_type | text | product_page / firmware_notice / review / price_page / forum_thread 等 |
| canonical_url | text | 去重后的标准 URL |
| external_id | text nullable | 外部 ID，如站点产品 ID |
| title | text nullable | 条目标题 |
| author_name | text nullable | 作者；UGC 场景默认可不存 |
| published_at | timestamptz nullable | 发布时间 |
| fetched_at | timestamptz nullable | 获取时间 |
| language | text nullable | 内容语言 |
| content_hash | text nullable | 用于变更检测 |
| metadata_json | jsonb | 轻量元数据 |
| derived_summary | text nullable | 我们自己的摘要，不是原文全文 |
| citation_label | text nullable | 面向 UI 的引用标签 |
| source_status | text | active / changed / removed |
| created_at | timestamptz | 创建时间 |

## 7) `extracted_features`

用途：把 specs、support、review summary 统一映射成可评分 feature。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| source_item_id | bigint fk -> source_items.id | 来源条目 |
| feature_category | text | specification / optical / handling / price / reliability |
| feature_name | text | 如 `edge_sharpness_summary` / `weather_sealed` |
| feature_value_numeric | numeric(14,4) nullable | 数值值 |
| feature_value_text | text nullable | 文本值 |
| feature_value_json | jsonb nullable | 复杂值 |
| feature_unit | text nullable | 单位 |
| extraction_method | text | rules / parser / llm_summary / manual |
| is_derived | boolean | 是否为派生特征 |
| confidence_score | numeric(5,4) | 抽取置信度 |
| rationale | text nullable | 抽取说明 |
| created_at | timestamptz | 创建时间 |

## 8) `price_snapshots`

用途：保存时序价格快照。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| source_id | bigint fk -> sources.id | 来源站点 |
| source_item_id | bigint fk -> source_items.id nullable | 对应 source item |
| retailer_name | text | 零售商或聚合站名 |
| region | text nullable | 地区，如 US / UK |
| currency | char(3) | 币种 |
| price_amount | numeric(12,2) | 当前价格 |
| list_price_amount | numeric(12,2) nullable | 划线价或原价 |
| stock_status | text nullable | in_stock / backorder / discontinued 等 |
| condition | text nullable | new / used / refurbished |
| shipping_included | boolean nullable | 是否含运费 |
| captured_at | timestamptz | 快照时间 |
| product_url | text | 对应价格页 URL |
| notes | text nullable | 备注 |

## 9) `lens_scores`

用途：保存某个评分版本下的镜头总分与子分。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| scoring_version | text | 如 `v0` |
| overall_score | numeric(5,2) | 总分 |
| optical_score | numeric(5,2) | 光学分 |
| autofocus_handling_score | numeric(5,2) | AF/操控分 |
| value_score | numeric(5,2) | 性价比分 |
| user_reputation_score | numeric(5,2) nullable | 口碑分 |
| use_case_fit_score | numeric(5,2) | 使用场景适配总分 |
| reliability_risk_score | numeric(5,2) | 风险分，建议定义为“越高风险越高” |
| data_confidence_score | numeric(5,2) | 数据置信分 |
| score_status | text | draft / published |
| inputs_hash | text nullable | 输入特征快照 hash |
| computed_at | timestamptz | 计算时间 |
| notes | text nullable | 备注 |

## 10) `use_case_scores`

用途：保存每个使用场景的专门分数。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| scoring_version | text | 评分版本 |
| use_case_name | text | portrait / travel / landscape / video / macro 等 |
| score | numeric(5,2) | 分数 |
| confidence_score | numeric(5,2) | 该 use case 分数的置信度 |
| rationale_summary | text nullable | 简短解释 |
| computed_at | timestamptz | 计算时间 |

## 11) `score_explanations`

用途：保存“为什么是这个分数”的解释层，用于 UI 与审计。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| lens_id | bigint fk -> lenses.id | 所属镜头 |
| lens_score_id | bigint fk -> lens_scores.id nullable | 对应哪次 score 计算 |
| score_name | text | overall / optical / value 等 |
| explanation_text | text | 人类可读解释 |
| explanation_json | jsonb | 结构化解释，如 weights / buckets / penalties |
| supporting_feature_ids | jsonb | 参与解释的 feature ID 列表 |
| supporting_source_item_ids | jsonb | 参与解释的 source item ID 列表 |
| confidence_note | text nullable | 置信度说明 |
| created_at | timestamptz | 创建时间 |

## 12) `crawl_jobs`

用途：记录一次 crawler / importer / manual sync 任务。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| source_id | bigint fk -> sources.id | 针对哪个 source |
| job_type | text | discover / sync_specs / sync_prices / sync_support / summarize_reviews |
| scope_label | text nullable | 人类可读范围描述 |
| scope_json | jsonb nullable | 机器可读任务范围 |
| status | text | queued / running / succeeded / failed / blocked |
| requested_by | text nullable | 谁发起的 |
| scheduled_for | timestamptz nullable | 计划执行时间 |
| started_at | timestamptz nullable | 开始时间 |
| finished_at | timestamptz nullable | 结束时间 |
| items_discovered | integer default 0 | 发现数量 |
| items_processed | integer default 0 | 处理数量 |
| items_skipped | integer default 0 | 跳过数量 |
| error_count | integer default 0 | 错误数量 |
| config_json | jsonb nullable | 运行参数 |
| created_at | timestamptz | 创建时间 |

## 13) `crawl_logs`

用途：保存 crawl job 的日志与审计事件。

| field | type | 说明 |
| --- | --- | --- |
| id | bigserial pk | 主键 |
| crawl_job_id | bigint fk -> crawl_jobs.id | 所属任务 |
| source_id | bigint fk -> sources.id nullable | 来源 |
| level | text | debug / info / warning / error |
| event_at | timestamptz | 事件时间 |
| message | text | 日志消息 |
| item_url | text nullable | 涉及的 URL |
| http_status | integer nullable | HTTP 状态码 |
| duration_ms | integer nullable | 耗时 |
| context_json | jsonb nullable | 附加上下文 |

## 关系概览

```mermaid
erDiagram
    lenses ||--o{ lens_aliases : has
    lenses ||--o{ lens_specs : has
    lenses ||--o{ extracted_features : has
    lenses ||--o{ price_snapshots : has
    lenses ||--o{ lens_scores : has
    lenses ||--o{ use_case_scores : has
    lenses ||--o{ score_explanations : has

    sources ||--o{ source_policies : governs
    sources ||--o{ source_items : owns
    sources ||--o{ price_snapshots : emits
    sources ||--o{ crawl_jobs : targets
    sources ||--o{ crawl_logs : records

    source_items ||--o{ lens_specs : backs
    source_items ||--o{ extracted_features : backs
```

## 最小实现建议

第一版不要过度抽象，下面这些就够了：

1. `lenses`
2. `lens_aliases`
3. `lens_specs`
4. `sources`
5. `source_policies`
6. `source_items`
7. `extracted_features`
8. `price_snapshots`
9. `lens_scores`
10. `use_case_scores`
11. `score_explanations`
12. `crawl_jobs`
13. `crawl_logs`

如果下一轮需要再加表，优先考虑：

- `manual_review_tasks`
- `feature_taxonomies`
- `peer_groups`

但这三张表**不是** MVP 必需品。
