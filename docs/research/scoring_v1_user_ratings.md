# Scoring v1 与用户评价执行规格

更新时间：2026-05-02

## 目标

`scoring_v1` 要解决两件事：

1. 把专业测评、官网事实、价格、可靠性和使用场景拆得更清楚。
2. 让用户评价进入评分体系，但不能让少量、极端或低可信评价把总分带偏。

## v1 总分结构

```text
overall_score =
  0.25 * expert_review_score
+ 0.20 * core_performance_score
+ 0.15 * value_score
+ 0.15 * user_reputation_score
+ 0.10 * reliability_component
+ 0.10 * use_case_fit_score
+ 0.05 * data_confidence_score
```

说明：
- `reliability_component = 100 - reliability_risk_score`。
- `user_reputation_score` 缺失时默认 50，并降低总分置信度，而不是惩罚新品。
- 所有子分都继续使用中性收缩：证据越少，越靠近中性基线。

## 性价比与保值率

`value_score` 不能只看当前全新价格。v1 起应拆成四个部分：

```text
value_score =
  0.35 * current_new_price_position
+ 0.25 * used_price_position
+ 0.25 * retention_score
+ 0.15 * performance_per_price
```

### 价格输入

需要采集或人工录入：
- `launch_price`: 发售价或首发建议零售价。
- `current_new_price`: 当前全新市场价，中国用户默认使用京东自营/官方旗舰店或明确可信商品页。
- `current_used_price`: 当前二手成交价或可信二手报价，中国用户默认使用闲鱼二手中位参考价。
- `release_date`: 发布时间或上市时间。
- `price_region`: 地区，国内人民币优先。
- `price_condition`: 全新 / 二手 / 翻新。

中国价格口径：
- 京东全新价是默认国内全新参考价。
- 闲鱼二手价是默认国内二手参考价。
- 两者都必须显示采集状态；缺一项时，保值率和性价比分置信度下降。
- 闲鱼只允许保存聚合价格结果、采集时间和人工校验说明，不保存卖家、头像、聊天、图片、评论或个人信息。

### 跳水幅度

```text
new_price_drop_ratio = (launch_price - current_new_price) / launch_price
used_price_drop_ratio = (launch_price - current_used_price) / launch_price
```

解释：
- 全新价跳水大，说明市场认可度或定价稳定性偏弱，但也可能带来短期购买价值。
- 二手价跳水大，说明保值率偏弱，对长期持有用户不利。

### 发布时间校正

发布越久，保值率在性价比中的占比越大。

```text
age_months = months_between(today, release_date)
retention_weight_multiplier = clamp(age_months / 36, 0.25, 1.0)
```

建议：
- 发布 0-6 个月：保值率只作弱信号。
- 发布 6-18 个月：保值率开始进入主要判断。
- 发布 18-36 个月：保值率权重逐步接近完整权重。
- 发布 36 个月以上：保值率是性价比核心指标之一。

### 保值率分

```text
retention_ratio = current_used_price / launch_price
age_adjusted_retention = retention_ratio / expected_retention_for_age(age_months)
retention_score = normalize(age_adjusted_retention)
```

`expected_retention_for_age` 需要按品类和品牌逐步校准。MVP 可先用保守默认曲线：
- 6 个月：0.78
- 12 个月：0.68
- 24 个月：0.55
- 36 个月：0.45

注意：
- 新品缺二手价时，不应强行给保值率结论。
- 二手样本不足时，`retention_score` 置信度必须降低。
- 国内价格和海外价格不能直接混算，必须标记地区和币种。

## 用户评价数据模型

第一版只接入站内用户评价。

建议模型：`UserProductReview`

字段：
- `product_type`: `lens` / `camera`
- `lens_id`: 可空
- `camera_id`: 可空
- `user_id`: 可空，匿名评价可用会话或哈希标识
- `ownership_status`: `owned` / `rented` / `tested` / `unverified`
- `usage_months`
- `rating_overall`
- `rating_image_quality`
- `rating_autofocus`
- `rating_video`
- `rating_handling`
- `rating_value`
- `use_cases`: list
- `pros`: list
- `cons`: list
- `review_text`
- `helpful_count`
- `abuse_status`: `clean` / `flagged` / `hidden`
- `created_at`

## 用户评价权重

```text
review_weight =
  ownership_weight
* usage_duration_weight
* completeness_weight
* recency_weight
* abuse_quality_weight
```

建议初始值：
- 已购买：1.00
- 租赁或长期试用：0.85
- 短期试用：0.65
- 未验证：0.40

使用时长：
- 0 个月或未知：0.50
- 1-2 个月：0.70
- 3-6 个月：0.90
- 6 个月以上：1.00

## 贝叶斯平均

避免少量评价过度影响：

```text
bayesian_score = (prior_mean * prior_weight + weighted_review_mean * review_weight_sum)
               / (prior_weight + review_weight_sum)
```

建议：
- `prior_mean = 50`
- `prior_weight = 12`
- 每条评价最大权重不超过 1.0

## 用户口碑置信度

```text
user_reputation_confidence =
  0.35 * sample_size_score
+ 0.25 * verified_ownership_ratio
+ 0.20 * use_case_coverage
+ 0.10 * recency_score
+ 0.10 * moderation_health
```

约束：
- 少于 5 条有效评价时，最高置信度不超过 0.35。
- 少于 15 条有效评价时，最高置信度不超过 0.60。
- 被标记或隐藏的评价不进入评分。

## 展示规则

详情页展示：
- 用户口碑分。
- 有效评价数。
- 常见优点。
- 常见缺点。
- 场景分布。
- “用户评价暂未充分覆盖”的置信度提示。

不展示：
- 外部平台用户评论全文。
- 个人身份信息。
- 用户图片。
- 登录后或私有接口内容。

## 实施顺序

1. 新增用户评价模型和迁移。
2. 新增只读/创建评价 API。
3. 新增评分聚合服务 `user_reputation.py`。
4. 新增 `scoring_v1.py`，保留 `scoring_v0.py`。
5. 前端详情页增加用户评价模块。
6. 后台增加评价审核字段。
7. 加入测试：少量评价、极端评价、被隐藏评价、新品无评价。
