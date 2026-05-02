# Source Enrichment Round 2

日期：2026-05-01

本轮是更详细的公开来源扫描与 policy 扩展，不是正式 crawler。没有批量抓取外部网站，没有访问登录后内容，没有保存第三方全文、论坛评论全文、用户身份信息或用户图片。

## 产品方向

LensRate 面向中国消费者，界面与解释默认使用中文。英文可以作为辅助切换，但信息架构应以中文用户买相机/买镜头的决策方式组织：

1. 先看人的判断：论坛长期反馈、中文社区讨论、专业测评媒体、摄影杂志、购物口碑。
2. 再看市场信号：价格、库存、二手价格、折扣深度、购物网站评分。
3. 最后看事实校验：官网参数、固件、支持公告、兼容性说明。

官网数据不能成为“评分观点”的核心，只能作为事实层和置信度层。

## Source 优先级

### P0：测评媒体与摄影杂志

用途：

- camera/lens review metadata
- author / published_at
- LensRate 自己写的摘要
- pros/cons topic tags
- optical / AF / handling / video / value feature signals
- rating metadata where clearly exposed

禁止：

- 保存原文全文
- 保存大段原文摘录
- 下载样张或图片
- 保存评论区内容

本轮登记/扩展：

- DPReview
- OpticalLimits
- LensTip
- The Digital Picture
- PetaPixel Reviews
- ePHOTOzine Reviews
- Photography Blog Reviews
- Amateur Photographer Reviews
- TechRadar Camera Reviews
- Digital Camera World Reviews

### P0/P1：论坛与中文社区信号

用途：

- 未来做中文消费者视角的长期口碑、争议主题、常见故障主题、推荐/劝退主题
- 只做聚合摘要、主题标签、证据链接

当前状态：

- 只登记 source policy
- policy_status=draft
- collection_mode=link_only
- 不启用自动采集

禁止：

- 论坛全文
- 评论全文
- 用户昵称/头像/主页
- 用户图片/样张原图
- 登录后页面
- 绕过反爬、验证码或访问控制

本轮登记：

- Xitek / 色影无忌 forums
- DPReview Forums
- ePHOTOzine Forums

### P1：购物网站评分与市场信号

用途：

- price snapshot
- stock status
- condition
- used price signal
- future aggregate rating signal if policy allows

当前只允许：

- 价格事实
- 商品链接
- 库存/成色/地区/币种

禁止：

- reviews/Q&A 全文
- 用户身份
- 评论镜像

本轮登记/扩展：

- B&H
- Adorama
- Idealo
- MPB
- KEH
- Wex Photo Video

### P2：官方相机/镜头事实

用途：

- specs
- release metadata
- firmware/support facts
- compatibility/support advisories
- MSRP reference

定位：

- 事实层
- 置信度层
- 评分解释的证据链

不是：

- 用户体验评分
- 口碑判断
- 主观推荐结论

## 新增 SourcePolicy 结果

本轮 seed source registry 从 22 个扩展到 35 个：

- professional_reviews 增加 7 个
- community_forum 增加 3 个，全部 draft/link_only
- retailer_price 增加 3 个

社区/论坛 source 虽然进入 registry，但当前不会通过 `SourcePolicyGate` 的自动处理，因为 policy 不是 approved。

## 下一步接口建议

### ReviewSummaryExtractor

输入：

- source_item
- product_type: lens / camera
- source policy

输出：

- review_metadata
- LensRate-authored summary
- feature candidates
- supporting_source_item_ids

不输出：

- 原文全文
- 样张
- 评论区

### CommunitySignalExtractor

当前只设计接口，不启用。

未来必须满足：

- policy_status=approved
- collection_mode=summarize_only 或 link_only
- 不保存全文
- 不保存用户身份
- 只输出聚合主题和证据链接

### ShoppingSignalExtractor

当前可先做：

- price snapshot
- condition
- stock_status
- region/currency

未来如要使用用户评分：

- 只保存聚合 rating/count
- 不保存单条评论
- 不保存用户名

## 参考来源

- The Digital Picture: https://www.the-digital-picture.com/
- DPReview: https://www.dpreview.com/
- LensTip: https://www.lenstip.com/
- PetaPixel Reviews: https://petapixel.com/reviews/
- ePHOTOzine Reviews: https://www.ephotozine.com/reviews
- Photography Blog Reviews: https://www.photographyblog.com/reviews/
- Amateur Photographer Reviews: https://amateurphotographer.com/reviews/
- Xitek / 色影无忌: https://www.xitek.com.cn/
