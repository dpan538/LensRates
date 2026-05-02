# 东亚信源采集轮次 1

Date: 2026-05-01

本轮目标：扩展中国、日本、韩国等东亚相机/镜头信源地图，重点补足中文互联网测评、视频测评候选、日本测评媒体、日本零售/二手、韩国测评与价格比较。

本轮没有实现正式 crawler，没有抓取 Bilibili 视频/字幕/弹幕/评论，没有批量抓论坛或社区内容，没有保存第三方全文、用户身份、用户图片或登录后内容。

## 结果

- Source registry 从 65 个扩展到 83 个。
- 新增东亚来源 18 个。
- `audit_seed_sources --requested-by codex-east-asia-source-round1` 已执行。
- 审计结果：64 个允许进入 metadata/link 级准备，19 个被 SourcePolicyGate 阻断。
- 被阻断的主要是 Bilibili、微博账号、论坛、UGC、Kakaku 评价、淘宝/天猫/闲鱼等高风险平台。

## 关键结论

### Bilibili 可以登记，但本轮不能爬

Bilibili 上的相机/镜头测评非常重要，尤其是影像狗、相机Beta、个人 UP 主的长期测评。但当前阶段不能做自动抓取：

- 不抓视频文件。
- 不抓字幕/transcript。
- 不抓弹幕。
- 不抓评论。
- 不抓 UP 主身份画像。
- 不用私有 App/API。
- 不绕登录、验证码、反爬或访问控制。

推荐未来路径：

1. 只允许人工录入公开视频链接、标题、发布时间、频道名。
2. 如有授权 transcript，可由人工导入摘要素材。
3. LensRate 只存自写摘要、topic labels、评分影响说明。
4. 所有处理继续经过 `SourcePolicyGate`。

### 日本测评内容可以做中文摘要，不做全文翻译

日本测评源对镜头手感、作例、二手价格、日系用户偏好很有价值。可行方式是：

- 保存 source metadata、canonical URL、标题、发布时间、语言。
- 生成 LensRate 自写中文摘要。
- 不保存原文全文。
- 不做整篇翻译再发布。
- 不保存样张或用户图片。

## 新增中国来源

| Source | URL | Type | Current Policy |
| --- | --- | --- | --- |
| Guangcanshu / 光参数 lens tests | https://www.guangcanshu.com/ | public_lens_database | metadata/summary candidate |
| CameraBeta / 相机Beta social posts | https://www.weibo.com/camerabeta | community_ugc | blocked / link_only draft |
| Bilibili camera/lens reviews | https://www.bilibili.com/ | community_ugc | blocked / link_only draft |
| Yingxiang Gou / 影像狗 video reviews | https://www.bilibili.com/ | community_ugc | blocked / link_only draft |

## 新增日本来源

| Source | URL | Type | Current Policy |
| --- | --- | --- | --- |
| DC Watch Japan | https://dc.watch.impress.co.jp/ | professional_reviews | summarize_only |
| Photo Yodobashi | https://photo.yodobashi.com/ | professional_reviews | summarize_only |
| Map Camera KASYAPA | https://www.mapcamera.com/ | professional_reviews | summarize_only |
| Asobinet / とるなら lens database | https://asobinet.com/ | public_lens_database | collect_metadata_only |
| GANREF gear reviews | https://ganref.jp/ | community_ugc | blocked / link_only draft |
| Kakaku camera/lens price and reviews | https://kakaku.com/ | price_aggregator | blocked / link_only draft |
| Yodobashi Camera retail | https://www.yodobashi.com/ | retailer_price | collect_facts |
| Bic Camera retail | https://www.biccamera.com/ | retailer_price | collect_facts |
| Camera Kitamura retail | https://shop.kitamura.jp/ | retailer_price | collect_facts |

## 新增韩国来源

| Source | URL | Type | Current Policy |
| --- | --- | --- | --- |
| Popco.net Korea reviews | https://www.popco.net/ | professional_reviews | summarize_only |
| SLR Club Korea | https://www.slrclub.com/ | community_forum | blocked / link_only draft |
| Danawa camera/lens prices | https://prod.danawa.com/list/?cate=12237500 | price_aggregator | collect_facts |
| Enuri camera/lens prices | https://www.enuri.com/ | price_aggregator | collect_facts |
| Naver Blog camera/lens posts | https://blog.naver.com/ | community_ugc | blocked / link_only draft |

## 产品意义

东亚信源应该在 LensRate 中形成三层权重：

1. 中文社区/视频/购物体验：最贴近目标用户，但必须合规阻断正文和用户信息。
2. 日本/韩国专业测评与价格：可补足东亚使用偏好、二手价格、机身镜头组合经验。
3. 中国/日本/韩国官方事实：只做规格、固件、兼容性和本地命名校验。

## 下一步接口建议

新增 extractor interface，但默认 disabled：

- `ManualVideoReviewLinkImporter`
  - 输入：人工录入链接、标题、频道、语言、产品匹配、topic labels。
  - 禁止：自动拉取视频、字幕、弹幕、评论。

- `TranslatedReviewSummaryBuilder`
  - 输入：人工或授权摘要素材、source metadata。
  - 输出：LensRate 自写中文摘要和 feature rationale。
  - 禁止：整篇翻译、全文存储。

- `EastAsiaPriceSnapshotExtractor`
  - 输入：已批准零售/价格比较页面。
  - 输出：价格、货币、库存、condition、时间戳。
  - 禁止：用户评价、卖家画像、Q&A。
