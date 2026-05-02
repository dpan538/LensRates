# Recommended MVP Scope

## 目标

第一版的目标不是“全网镜头情报系统”，而是一个**可上线、可追溯、可解释**的镜头评分与评价 MVP：

1. 先把**官方事实层**做稳。
2. 再把**专业评测摘要层**做薄而清楚。
3. 只做**低频价格快照**，不做复杂比价情报网。
4. 用 10 到 20 支镜头做种子数据集，把数据模型、解释链路和评分模型先跑通。

## 第一版建议只做的内容

### 1) 官方参数

纳入：

- 官方 product/spec 页面
- 规格字段结构化
- 型号别名与中文名称清洗

目的：

- 构建镜头主数据
- 形成最可靠的 facts layer

### 2) 官方固件 / 支持 / 兼容信息

纳入：

- firmware version
- release date
- update note 摘要
- compatibility / support advisory
- recall / service notice metadata

目的：

- 支撑 reliability / risk
- 支撑 data confidence

### 3) 专业评测 metadata + 我们自己的摘要

纳入：

- review title
- author
- source
- published date
- rating metadata（如果页面公开提供）
- 我们自己的摘要与 pros / cons 结构化结论

不纳入：

- 评测全文
- 样片库
- 大段原文复刻

目的：

- 支撑 optical / AF / handling / use-case fit

### 4) 价格 snapshot

纳入：

- 官方价 / MSRP
- 1 到 3 个公开零售或聚合价格源
- 低频时间点快照

不纳入：

- 高频价格监控
- 动态库存推送
- 大规模价格站覆盖

目的：

- 支撑 value score
- 给用户一个“当前大概多少钱”的感知

### 5) 10 到 20 支镜头 seed dataset

建议先做 16 支，覆盖：

- 全画幅 / APS-C
- 定焦 / 变焦
- 原厂 / 副厂
- 高端 / 中端 / 相对入门
- 静态摄影 / 视频友好

建议种子清单：

| brand | lens |
| --- | --- |
| Sony | FE 24-70mm F2.8 GM II |
| Sony | FE 50mm F1.4 GM |
| Canon | RF 24-70mm F2.8 L IS USM |
| Canon | RF 50mm F1.8 STM |
| Nikon | NIKKOR Z 24-70mm f/2.8 S |
| Nikon | NIKKOR Z 50mm f/1.8 S |
| Fujifilm | XF16-55mmF2.8 R LM WR II |
| Fujifilm | XF33mmF1.4 R LM WR |
| Sigma | 24-70mm F2.8 DG DN II \| Art |
| Sigma | 56mm F1.4 DC DN \| Contemporary |
| Tamron | 28-75mm F/2.8 Di III VXD G2 |
| Tamron | 17-50mm F/4 Di III VXD |
| Panasonic | LUMIX S PRO 24-70mm F2.8 |
| Panasonic | LUMIX S 50mm F1.8 |
| Leica | Summicron-SL 35 f/2 ASPH. |
| Leica | APO-Summicron-SL 35 f/2 ASPH. |

### 6) 最小评分算法

第一版建议先上线以下分数：

- overall score
- optical score
- autofocus & handling score
- value score
- reliability risk score
- data confidence score

可先弱化或隐藏：

- user reputation score
- community-derived topic / complaint score

原因很简单：MVP 还没有合规的社区数据层，没必要假装自己已经有了。

## 第一版明确不做

以下内容建议明确排除在 MVP 之外：

1. 小红书全文
2. B 站视频正文、弹幕、评论区
3. 知乎回答全文 / 评论区
4. 贴吧全文 / 评论区
5. 论坛全文 / 评论区 / 用户档案
6. 用户画像
7. 用户图片、样片原图下载
8. 社区口碑“热度榜”
9. 任何需要登录、验证码、App 接口、设备指纹的抓取

## MVP 页面层建议

第一版页面建议只需要三类：

### Lens detail

- 规格卡片
- 价格卡片
- 官方 support / firmware 卡片
- 评测摘要卡片
- 分数卡片
- 解释与来源卡片

### Lens list / compare

- 品牌 / 卡口 / 画幅 / 焦段 / 价格范围过滤
- overall / value / optical 排序
- data confidence 标记

### Admin / curation

- source 管理
- source_policy 审核
- seed dataset 导入
- review summary 审核

## 为什么这个 MVP 范围是合适的

因为它同时满足了四件事：

1. **合规**：先避开高风险 UGC。
2. **可解释**：所有重要结论都能回链到 source。
3. **工程上可落地**：不需要一开始就建复杂分布式采集系统。
4. **产品上有价值**：用户已经能看到规格、价格、支持信息和专业评测结论。

## MVP 成功标准

第一版如果能做到下面这些，就已经足够成功：

1. 16 支种子镜头全部有完整事实卡片。
2. 每支镜头至少有 1 个官方参数源、1 个官方支持源、1 到 2 个评测源、1 到 3 个价格源。
3. 每个分数都能看到 explanation 与 source links。
4. 每条自动抽取结果都能在 admin 中人工复核。
5. 没有任何高风险社区抓取依赖。
