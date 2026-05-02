# Feature Coverage Matrix

本表用于回答两个问题：

1. 哪些 feature 可以被当前可行 source 支持？
2. 哪些 feature 适合做 MVP，哪些应该后置？

## 说明

- `required_source_type` 是最低可行来源，不代表只能有一种来源。
- `extraction_method` 不是最终技术实现，而是推荐的提取路径。
- `confidence_level` 是预估的**可实现置信度**，不是最终用户看到的 `data_confidence_score`。
- `MVP_priority` 约定：
  - `P0`: 第一版就做
  - `P1`: 第一版可选，资源允许时做
  - `P2`: 第二阶段
  - `Deferred`: 暂缓

| feature_name | category | required_source_type | extraction_method | confidence_level | MVP_priority |
| --- | --- | --- | --- | --- | --- |
| canonical lens identity | specification features | official_brand_specs | rule-based parse + manual canonicalization | High | P0 |
| mount / sensor format / lens family | specification features | official_brand_specs | structured spec parsing | High | P0 |
| focal length / max aperture / min aperture | specification features | official_brand_specs | structured spec parsing | High | P0 |
| optical construction / special elements | specification features | official_brand_specs | structured spec parsing | High | P0 |
| min focus distance / max magnification | specification features | official_brand_specs | structured spec parsing | High | P0 |
| filter size / dimensions / weight | specification features | official_brand_specs | structured spec parsing | High | P0 |
| weather sealing / OIS / teleconverter compatibility | specification features | official_brand_specs, official_support_compatibility | structured spec parsing + rule mapping | High | P0 |
| AF motor / focus ring / aperture ring / control buttons | autofocus/handling features | official_brand_specs | structured parse + controlled vocabulary mapping | Medium-High | P0 |
| firmware availability / latest firmware recency | reliability/risk features | official_support_firmware | version/date extraction | High | P0 |
| compatibility issues / support advisories / recalls | reliability/risk features | official_support_notice | notice parsing + issue taxonomy tagging | High | P0 |
| optical performance summary (sharpness, CA, distortion, flare, bokeh) | optical features | professional_reviews | human-reviewed LLM summary + feature extraction with citations | Medium | P0 |
| AF performance summary | autofocus/handling features | professional_reviews | summary extraction into ordinal buckets | Medium | P0 |
| handling/build summary | autofocus/handling features | professional_reviews | summary extraction + checklist mapping | Medium | P0 |
| current retailer price | market/price features | retailer_price, price_aggregator | low-frequency price snapshot extraction | Medium-High | P0 |
| official price / MSRP | market/price features | official_price, official_brand_specs | structured parse | High | P0 |
| price dispersion across sellers | market/price features | retailer_price, price_aggregator | compare latest snapshots across sources | Medium | P1 |
| price trend / discount depth | market/price features | retailer_price, price_aggregator | scheduled snapshots + time-series aggregation | Medium | P1 |
| Chinese model aliases / local naming variants | specification features | public_lens_database, community_forum | metadata extraction + manual QA | Medium | P1 |
| user sentiment summary | user sentiment features | community_ugc, community_forum, community_video | compliant summarization only, no full-text retention | Low | Deferred |
| topic / complaint taxonomy | topic/complaint features | official_support_notice, community_ugc | issue tagging + corroboration rules | Medium on official / Low on community | P1 for official only |
| portrait fit | use-case fit features | official_brand_specs, professional_reviews | derived heuristic from focal length, aperture, bokeh, AF summary | Medium | P1 |
| travel / street fit | use-case fit features | official_brand_specs, professional_reviews, price sources | derived heuristic from size, weight, range, handling, price | Medium | P1 |
| landscape fit | use-case fit features | professional_reviews, official_brand_specs | derived heuristic from wide end, edge sharpness, distortion, flare | Medium | P1 |
| video fit | use-case fit features | official_brand_specs, professional_reviews, official_support_firmware | derived heuristic from AF smoothness, breathing claims, controls, stabilization | Medium | P1 |
| sports / wildlife fit | use-case fit features | official_brand_specs, professional_reviews | derived heuristic from reach, AF summary, stabilization, weight | Medium | P2 |
| macro / close-up fit | use-case fit features | official_brand_specs, professional_reviews | direct from magnification, min focus, review close-up notes | Medium-High | P1 |
| reliability risk score inputs | reliability/risk features | official_support_firmware, official_support_notice | issue counting + severity mapping + recency weighting | High | P0 |
| source coverage / cross-source agreement | data confidence features | all source types | provenance graph + completeness rules | High | P0 |
| extraction stability / QA status | data confidence features | internal processing metadata | pipeline metadata aggregation | High | P0 |

## 对 MVP 最关键的可支持能力

### 已经足够支撑 MVP 的

1. 官方规格事实
2. 官方 firmware / support facts
3. 专业评测摘要
4. 价格快照
5. 基础 reliability / confidence signals

### 还不应该在 MVP 承诺的

1. 中文社区口碑全量覆盖
2. 跨平台 sentiment 排名
3. 评论区级别 complaint mining
4. 用户画像或“摄影人群偏好”建模

## 建议的 MVP feature 组合

第一版建议直接支持以下卡片字段：

- 基础规格：卡口、画幅、焦距、光圈、重量、尺寸、放大倍率、防抖、防尘防滴
- 支持信号：最近固件时间、固件更新次数、兼容性说明、已知官方问题
- 评测摘要：光学表现、AF/操控、视频友好度、主要优缺点
- 价格信号：官方价、当前价、折扣幅度、价格更新时间
- 评分信号：overall、optical、AF/handling、value、reliability risk、data confidence
