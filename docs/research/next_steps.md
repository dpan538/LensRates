# Next Steps

下面是建议的下一轮开发路径，默认目标是：在 Django + PostgreSQL 上搭起一个能跑 seed dataset、source policy、基础 ingest 和评分解释的最小平台。

## 1. 如何搭建 Django/PostgreSQL 最小平台

### 1.1 技术栈建议

- Django 5.x
- PostgreSQL 16
- Django REST Framework
- `httpx` 作为 fetch client
- `selectolax` 或 `BeautifulSoup + lxml` 作为 HTML parser
- Django Admin 作为第一版运营与审核后台

### 1.2 Django app 切分建议

建议至少拆成这几个 app：

1. `catalog`
   - `lenses`
   - `lens_aliases`
   - `lens_specs`

2. `sources`
   - `sources`
   - `source_policies`
   - `source_items`

3. `pricing`
   - `price_snapshots`

4. `scoring`
   - `extracted_features`
   - `lens_scores`
   - `use_case_scores`
   - `score_explanations`

5. `ingestion`
   - `crawl_jobs`
   - `crawl_logs`
   - fetch / extract / normalize pipeline

### 1.3 第一阶段最小能力

先不要一上来就做复杂任务系统。第一阶段做到这些就够了：

1. Django models + migrations
2. Django admin 可维护 source / policy / lens
3. `manage.py` commands:
   - `import_seed_lenses`
   - `sync_source_specs`
   - `sync_source_support`
   - `sync_source_prices`
   - `recompute_scores`
4. 一个只读 API：
   - lens list
   - lens detail
   - score explanations

### 1.4 先别急着上 Celery

我的建议是：

- **先用 management commands + cron / scheduler**
- 等 2 到 3 类 source 跑稳后，再考虑 Celery / RQ / Dramatiq

原因：

- 这项目当前最大难点不是吞吐量，而是 policy、标准化和解释链路

## 2. 如何创建 seed dataset

### 2.1 先人工做，不自动发现

第一批 10 到 20 支镜头建议人工 curated，来源于：

- 官方产品页
- 官方 support 页
- 1 到 2 个专业评测
- 1 到 3 个价格页

### 2.2 seed dataset 建议字段

建议先做一个 CSV 或 YAML 清单，字段至少包括：

- brand
- model_name
- normalized_name
- mount
- sensor_format
- lens_type
- primary_official_url
- support_url
- review_urls
- price_urls
- notes

### 2.3 seed dataset 的目标

不是追求“多”，而是追求：

1. 多品牌覆盖
2. 多档位覆盖
3. 多镜头类型覆盖
4. 能暴露 schema 和 scoring 的缺口

## 3. 如何写 source_policy

### 3.1 policy 先于 crawler

下一轮建议先做 `source_policy` 模板，再写任何 source extractor。

### 3.2 最小 policy 审核流程

1. 新 source 录入 `sources`
2. 人工审阅 robots / ToS / 登录要求 / 风险等级
3. 录入 `source_policies`
4. policy 状态从 `draft` 变为 `approved`
5. 该 source 才允许执行自动 sync

### 3.3 policy 建议分层

- `collect_facts`
- `collect_metadata_only`
- `summarize_only`
- `link_only`
- `avoid`

### 3.4 source_policy 必写项

- login_required
- collection_mode
- allowed_fields
- blocked_fields
- store_raw_html
- store_full_text
- pii_allowed
- max_requests_per_hour
- review_notes

## 4. 如何设计 crawler framework

### 4.1 建议的 pipeline

```text
SourcePolicyGate
  -> Discoverer
  -> Fetcher
  -> Extractor
  -> Normalizer
  -> Writer
  -> FeatureBuilder
  -> ScoreRecompute
```

### 4.2 每层职责

#### SourcePolicyGate

- 检查 source 是否已批准
- 检查 collection_mode
- 检查频率限制

#### Discoverer

- 发现 source item URL
- 做 URL 去重
- 不做激进翻页和深抓

#### Fetcher

- 标准 HTTP 获取
- 控制 UA、重试、超时、频率
- 记录抓取元信息

#### Extractor

- 每个 source 一个 extractor
- 输出标准化字段，不输出业务分数

#### Normalizer

- 统一型号名
- 统一 mount / sensor / lens_type
- 做 alias 映射

#### Writer

- 写入 `source_items`、`lens_specs`、`price_snapshots`
- 不长期保留不必要 raw 内容

#### FeatureBuilder

- 把 facts / summaries 转成 `extracted_features`

#### ScoreRecompute

- 仅使用 `extracted_features`
- 评分逻辑版本化

### 4.3 一个很重要的约束

**Extractor 不要直接写业务分数。**

先写 facts，再写 features，最后再算 score。这样可解释性会好很多。

## 5. 哪些 crawler 可以第一批开发

### P0: 官方参数 crawler

优先顺序建议：

1. Nikon official product + download center
2. Fujifilm product + firmware + compatibility
3. Tamron product + firmware catalog
4. Sigma product + firmware news
5. Sony support/spec pages
6. Panasonic help/spec + firmware pages
7. Leica product + downloads
8. Canon product + support advisories

理由：

- 风险相对低
- 数据质量高
- 对 MVP 分数最关键

### P0: 价格 snapshot crawler

建议只做：

1. B&H
2. Adorama
3. Idealo
4. 官方商城价

策略：

- 低频
- 固定镜头列表
- 固定 product URL
- 不做搜索页抓取

### P1: 专业评测 metadata crawler

建议只做：

1. DPReview lens hub / review index
2. OpticalLimits review index
3. LensTip lens index / review index

策略：

- 先抓 metadata
- 正文摘要可先半人工、后自动

## 6. 哪些 crawler 必须暂缓

以下 crawler 建议明确延后：

1. 小红书
2. B 站视频页深抓、评论、弹幕
3. 知乎回答全文与评论区
4. 百度贴吧
5. 摄影论坛评论区与用户页
6. 任何需要登录的社区页
7. 任何 App 私有接口
8. 用户样片下载器
9. 用户评论全文抓取器
10. 用户画像 / 账号画像 crawler

## 7. 下一轮最实际的交付顺序

建议按下面的顺序推进：

1. 建 Django 项目与数据库 schema
2. 写 `source_policy` 模板与 admin
3. 手工导入 16 支 seed lenses
4. 实现 2 到 3 个官方 source extractor
5. 跑通 `source_items -> lens_specs -> extracted_features -> lens_scores`
6. 再接 1 到 2 个价格源
7. 最后再补 1 到 2 个专业评测源

## 8. 我会优先建议下一轮做什么

如果下一轮要直接开工，我建议第一批任务就是这 6 个：

1. 初始化 Django / PostgreSQL 项目
2. 建立本轮文档对应的数据表
3. 写 seed dataset fixture
4. 写 `source_policy` model + admin
5. 先做 Nikon / Fujifilm / Tamron 三个官方 source extractor
6. 实现最小 `recompute_scores` 命令

这样做的好处是：我们会很快从“研究结论”进入“能跑通一条完整链路”的状态。
