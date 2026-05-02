# Scoring Model v0

本评分模型追求三件事：

1. **可解释**：每个分数都能说清楚“为什么”。
2. **可追溯**：每个分数都能追到 source 和 extracted feature。
3. **对稀疏数据保守**：证据少时，不给出看起来过度自信的高分。

## 1. 评分原则

### 1.1 分数范围

- 所有 performance score 采用 `0-100`
- `reliability_risk_score` 也采用 `0-100`，但定义为：
  - **越高表示风险越高**
  - UI 上应单独展示，不要让用户误会“高分=好”

### 1.2 证据优先级

默认信任顺序建议如下：

1. 官方规格与官方 support facts
2. 专业评测摘要
3. 公开价格快照
4. 公开数据库交叉校验
5. 社区口碑摘要（后置）

### 1.3 稀疏数据收缩

为避免“只有一篇好评就冲到高分”，建议使用**中性收缩**：

```text
displayed_score = baseline * (1 - confidence) + raw_score * confidence
```

其中：

- `raw_score` = 当前证据计算出的原始分
- `confidence` = 0 到 1
- `baseline` = 中性基线

建议基线：

- performance scores: `60`
- user_reputation_score: `50`
- reliability_risk_score: `35`

## 2. 置信度处理

### 2.1 子分置信度

每个子分都应有独立置信度：

```text
subscore_confidence =
  0.35 * coverage +
  0.25 * source_diversity +
  0.20 * agreement +
  0.20 * recency
```

建议解释：

- `coverage`: 该子分所需 feature 实际覆盖比例
- `source_diversity`: 是否同时来自官方、评测、价格等不同 source type
- `agreement`: 多来源是否一致
- `recency`: 数据是否足够新

### 2.2 总体数据置信分

`data_confidence_score` 作为单独的分数显示，也作为 overall score 收缩系数的重要输入。

## 3. 分数定义总览

| score_name | 含义 | MVP 可用性 |
| --- | --- | --- |
| overall score | 综合购买与使用参考分 | Yes |
| optical score | 光学表现分 | Yes |
| autofocus & handling score | AF 与操控分 | Yes |
| value score | 性价比分 | Yes |
| user reputation score | 用户口碑分 | Partial / later |
| use-case fit score | 使用场景适配分 | Yes |
| reliability risk score | 已知风险分，越高越危险 | Yes |
| data confidence score | 数据完整度与可信度分 | Yes |

## 4. Optical Score

### 输入 feature

- center sharpness summary
- edge sharpness summary
- chromatic aberration control
- distortion control
- flare / ghosting control
- bokeh quality summary
- close-up performance
- official optical hints（如特殊镜片、MTF，仅作弱辅助）

### 计算逻辑

建议权重：

```text
center sharpness      0.25
edge sharpness        0.20
CA control            0.15
distortion control    0.10
flare control         0.10
bokeh quality         0.10
close-up performance  0.10
```

```text
optical_raw = weighted_mean(feature_scores)
optical_score = 60 * (1 - optical_confidence) + optical_raw * optical_confidence
```

### 置信度处理方式

- 只有官方规格、没有专业评测时，`optical_confidence` 应明显下降
- 同一镜头有多家专业评测互相印证时，`agreement` 上升

### 为什么对用户有意义

因为用户真正关心的不是镜片片数，而是：

- 清不清楚
- 边角怎么样
- 逆光行不行
- 虚化顺不顺

`optical_score` 是最接近“成像结果”的核心分数。

## 5. Autofocus & Handling Score

### 输入 feature

- AF motor type / vendor claim
- review-derived AF speed summary
- review-derived AF accuracy summary
- AF noise / smoothness
- manual focus feel
- physical controls（aperture ring, AFL, lock, custom buttons）
- weather sealing / build notes
- weight / size / balance
- breathing / stabilization / video handling notes

### 计算逻辑

建议权重：

```text
AF speed/accuracy     0.35
AF noise/smoothness   0.10
manual focus feel     0.10
controls/ergonomics   0.15
build/weather sealing 0.10
size/weight balance   0.10
video-friendliness    0.10
```

```text
af_handling_raw = weighted_mean(feature_scores)
af_handling_score = 60 * (1 - af_handling_confidence) + af_handling_raw * af_handling_confidence
```

### 置信度处理方式

- 只有官方 claim、没有实测 review 时，AF 相关置信度不应过高
- 若 support notices 多次涉及 AF/compatibility，需对 raw score 施加 penalty

### 为什么对用户有意义

镜头好不好用，往往不止是画质。很多用户在真实使用中更在意：

- 对焦快不快
- 对焦稳不稳
- 视频转焦顺不顺
- 长时间拿着累不累

这个分数就是在回答这些问题。

## 6. Value Score

### 输入 feature

- latest street price
- MSRP / official price
- price dispersion across sellers
- peer-group price percentile
- performance index（可用 optical + AF/handling 的组合）
- support longevity / firmware activity

### 计算逻辑

先定义 peer group，例如：

- full-frame fast standard zoom
- APS-C fast prime
- compact travel zoom

建议权重：

```text
peer price position     0.40
performance index       0.40
support longevity       0.10
discount depth/trend    0.10
```

```text
value_raw = weighted_mean(feature_scores)
value_score = 60 * (1 - value_confidence) + value_raw * value_confidence
```

### 置信度处理方式

- price source 少于 2 个时，`value_confidence` 应保守
- 只有 MSRP 没有街价时，不建议给出很激进的 value 结论

### 为什么对用户有意义

用户买镜头时不只问“好不好”，还问“值不值”。

这个分数要表达的是：

- 在同类镜头里它贵不贵
- 以当前市场价来看，它的表现和价格是否匹配

## 7. User Reputation Score

### 输入 feature

后续合规接入社区摘要后，可使用：

- positive sentiment ratio
- negative sentiment ratio
- repeated complaint topics
- recommendation intent
- time stability（口碑是否持续）

### 计算逻辑

建议权重：

```text
sentiment balance       0.40
issue frequency         0.30
recommendation intent   0.20
time stability          0.10
```

```text
user_reputation_raw = weighted_mean(feature_scores)
user_reputation_score =
  50 * (1 - user_reputation_confidence) +
  user_reputation_raw * user_reputation_confidence
```

### 置信度处理方式

- 没有合规社区数据时，保持中性分 `50`
- 有社区数据但来源单一时，仍应低置信

### 为什么对用户有意义

专业评测讲的是测试结论，用户口碑讲的是长期使用体验。两者不是一回事。

但在 MVP 阶段，这个分数不应该被过度强调。

## 8. Use-Case Fit Score

### 输入 feature

来自 specs + review summary 的派生特征：

- focal length suitability
- max aperture suitability
- weight / size
- zoom versatility
- edge sharpness / flare / distortion
- AF performance
- stabilization / breathing
- magnification / minimum focus

### 计算逻辑

建议先计算多个 `use_case_scores`：

- portrait
- travel
- street
- landscape
- video
- macro
- sports / wildlife

然后定义默认 `use_case_fit_score`：

```text
use_case_fit_raw =
  weighted_mean(default_use_case_scores) + versatility_bonus
```

其中 `versatility_bonus` 很小，只用于奖励“多场景都不差”的镜头。

```text
use_case_fit_score =
  60 * (1 - use_case_fit_confidence) +
  use_case_fit_raw * use_case_fit_confidence
```

### 置信度处理方式

- 如果某场景所需 evidence 不足，则该场景分数低置信
- UI 可以显示“适合旅行/人像/视频”的标签，但应有来源解释

### 为什么对用户有意义

镜头不是抽象产品，用户最终关心的是：

- 适不适合我拍人像
- 适不适合旅行
- 适不适合视频

这部分是最接近购买决策的问题。

## 9. Reliability Risk Score

### 输入 feature

- official firmware update count
- critical support advisories
- compatibility warnings
- recall / service notices
- unresolved issue indicators
- issue recency

### 计算逻辑

建议定义为**风险分**，越高越危险：

```text
critical advisories         0.40
repeated firmware fixes     0.25
compatibility issues        0.20
recall/service notices      0.10
support stagnation signal   0.05
```

```text
reliability_risk_raw = weighted_mean(risk_feature_scores)
reliability_risk_score =
  35 * (1 - reliability_confidence) +
  reliability_risk_raw * reliability_confidence
```

整体总分中使用：

```text
reliability_component = 100 - reliability_risk_score
```

### 置信度处理方式

- 以官方 support source 为主时，置信度可以较高
- 社区故障传闻若无官方或多源印证，不应直接提高风险分

### 为什么对用户有意义

有些镜头参数和画质都不错，但：

- 固件兼容问题多
- 新机身适配慢
- 存在已知稳定性问题

这会明显影响购买和使用体验。

## 10. Data Confidence Score

### 输入 feature

- source coverage completeness
- source diversity
- cross-source agreement
- data recency
- extractor stability / manual QA

### 计算逻辑

建议权重：

```text
coverage completeness   0.25
source diversity        0.25
agreement               0.20
recency                 0.20
QA / extraction health  0.10
```

```text
data_confidence_score = weighted_mean(confidence_features)
```

### 置信度处理方式

这个分数本身就是置信度，因此不再做二次收缩。

### 为什么对用户有意义

它告诉用户：

- 这张镜头卡是不是“资料很完整”
- 当前分数值是不是值得信

这也是整个系统可解释性的关键。

## 11. Overall Score

### 输入 feature

使用前述子分：

- optical_score
- autofocus_handling_score
- value_score
- use_case_fit_score
- user_reputation_score
- reliability_component = `100 - reliability_risk_score`

### 计算逻辑

目标版建议权重：

```text
overall_raw =
  0.30 * optical_score +
  0.20 * autofocus_handling_score +
  0.20 * value_score +
  0.15 * use_case_fit_score +
  0.10 * user_reputation_score +
  0.05 * (100 - reliability_risk_score)
```

然后再按总体置信度收缩：

```text
overall_confidence = data_confidence_score / 100
overall_score = 60 * (1 - overall_confidence) + overall_raw * overall_confidence
```

### MVP 调整建议

在 MVP 没有合规社区数据层之前，可以把 `user_reputation_score` 权重暂时设为 `0`，然后对其他项重新归一化。

### 为什么对用户有意义

`overall_score` 不是“绝对画质榜”，而是一个更接近真实购买决策的综合参考：

- 成像怎么样
- 好不好用
- 值不值
- 有没有明显风险
- 现在这份数据靠不靠谱

## 12. 实施建议

1. 先把 feature extraction 做成可审计的中间层。
2. 评分逻辑全部版本化，至少保存 `scoring_version` 与 `inputs_hash`。
3. UI 同时显示 `score` 和 `data_confidence_score`。
4. 对 evidence 稀疏的镜头，宁可中性，也不要装作很确定。
