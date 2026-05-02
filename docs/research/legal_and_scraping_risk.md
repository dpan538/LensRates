# Legal And Scraping Risk

本文件是产品与工程边界建议，**不是正式法律意见**。上线前，仍建议由法务/业务/工程共同确认重点源站的 `robots.txt`、Terms of Service、频率限制与版权边界。

## 1. 总原则

本项目的目标是做一个**合规、可解释、可追溯**的镜头评分与评价应用，因此默认采取以下保守原则：

1. 优先使用**官方事实源**，而不是社区全文。
2. 对第三方评测与社区内容，优先保存**链接、元数据、我们自己的摘要**，而不是复制原文。
3. 不采集、不存储、不画像任何个人身份信息。
4. 不绕过任何访问控制，也不碰私有 App 接口。
5. 每个 source 必须先有 `source_policy`，再谈自动化采集。

## 2. 哪些数据可以低风险采集

以下数据通常可以作为 MVP 的低风险采集对象，但前提仍是先过 `source_policy` 审核：

### 2.1 官方参数事实

- 镜头品牌、型号、系列、卡口
- 画幅、焦距、最大/最小光圈
- 镜片结构、特殊镜片类型
- 最近对焦距离、最大放大倍率
- 滤镜口径、尺寸、重量
- 防抖、天气密封、AF 马达等公开规格

建议保存方式：

- 结构化字段
- 来源 URL
- 抽取时间
- 来源快照 hash 或引用 ID

### 2.2 官方支持与固件信息

- firmware version
- release date
- change log 摘要
- compatibility notes
- support advisories / bug fix notices
- recall / service notice metadata

建议保存方式：

- 结构化事实
- 我们自己的简短摘要
- 原始来源链接

### 2.3 公开价格快照

- 官方价 / MSRP
- 零售页当前价格
- 折扣价、是否有货、地区、币种
- 抓取时点的时间戳

建议保存方式：

- `price_snapshots`
- 只保留价格事实与时间戳
- 不保留整页 HTML 作为长期数据资产

### 2.4 公开镜头数据库的基础元数据

- 型号别名
- mount / format / lens type
- 发布年份
- 基础规格索引
- review availability / source discovery metadata

建议保存方式：

- 仅做 discovery 和交叉校验
- 不把第三方数据库当唯一真值

## 3. 哪些数据只能保存摘要和链接

以下内容应默认采取 `summarize only` 或 `link only`：

### 3.1 专业评测正文

可以保存：

- review title
- author
- published_at
- source URL
- 我们自己的 3 到 8 条摘要
- 可解释的 feature extraction 结果

不建议保存：

- 全文正文
- 大段原文摘录
- 原站评分页面的整页复制
- 原站样片集

### 3.2 社区口碑内容

可以保存：

- thread / note / video 的 URL
- 标题
- 发布时间
- 平台名
- 我们自己的主题摘要、争议点摘要
- 聚合后的 topic labels 与 sentiment buckets

不建议保存：

- 帖子全文
- 评论全文
- 弹幕全文
- 回答全文
- 逐条用户评论文本

### 3.3 故障 / 争议 / 投诉类信息

可以保存：

- “是否存在此类问题”的结构化结论
- 归纳后的 complaint topic
- 证据链接

不建议保存：

- 原帖大段引用
- 用户身份信息
- 用户上传图片与附件

## 4. 哪些数据不应采集

以下内容默认不应采集或长期存储：

1. 用户身份信息
   - 用户名
   - UID / profile ID
   - 头像
   - 个人主页链接
   - 粉丝数、关注关系
   - 地理位置、联系方式

2. 用户生成内容全文
   - 论坛全文
   - 评论全文
   - 弹幕全文
   - 私人问答内容

3. 用户上传媒体
   - 用户图片
   - 视频下载文件
   - 附件、压缩包
   - 样片原图

4. 需要登录、App、设备绑定或反爬绕过才能稳定访问的数据

5. 任何 private / undocumented API 返回的数据

6. 超出项目目的的数据
   - 行为画像
   - 兴趣标签
   - 用户关系图谱
   - 跨平台身份拼接

## 5. 明确禁止的行为

以下行为在本项目中应被明确禁止：

1. 绕过登录
2. 绕过验证码
3. 绕过反爬机制
4. 逆向或调用 App 私有接口
5. 伪造客户端身份以访问受限数据
6. 批量复制文章全文、评论全文、回答全文
7. 下载用户图片、用户视频、样片原图
8. 保存用户身份信息或建立用户画像
9. 无 policy 审核就把新 source 接入自动采集
10. 在高风险 source 上做高频并发访问

## 6. 建议的数据保存边界

### 6.1 可以长期保存

- lens canonical data
- lens specs
- firmware/support facts
- price snapshots
- source metadata
- 我们自己的摘要
- feature extraction 结果
- score 与 score explanation

### 6.2 只建议短期保存或不保存

- 原始 HTML
- 调试抓取日志中的页面片段
- 临时提取中间文本

建议：

- 官方低风险源如需调试，可短期保留原始抓取缓存
- 中高风险源默认不长期保留 raw page body
- 所有原始缓存都应设置 TTL 和清理策略

## 7. 每个 source 都应有 source_policy

推荐把 `source_policy` 作为接入前置条件。没有 policy，就不开发 crawler。

### 7.1 source_policy 至少应回答的问题

1. 这个 source 是否公开可访问？
2. 是否需要登录？
3. robots / ToS 是否允许目标访问方式？
4. 推荐模式是：
   - `collect_facts`
   - `collect_metadata_only`
   - `summarize_only`
   - `link_only`
   - `avoid`
5. 允许保存哪些字段？
6. 明确禁止保存哪些字段？
7. 是否允许保存 raw HTML？
8. 是否允许保存 full text？
9. 是否存在 PII / UGC / copyright 高风险？
10. 最大访问频率是多少？

### 7.2 建议的 policy 字段

```yaml
source_name: "Sony official lens support"
base_url: "https://www.sony.com/electronics/support/"
source_type: "official_support_firmware"
policy_status: "approved"
collection_mode: "collect_facts"
login_required: false
robots_review_required: true
tos_review_required: true
robots_checked_at: "2026-05-01"
tos_checked_at: "2026-05-01"
allowed_fields:
  - firmware_version
  - release_date
  - change_log_summary
  - compatibility_notes
  - manual_links
blocked_fields:
  - sample_images
  - user_forum_content
store_raw_html: false
store_full_text: false
store_user_content: false
pii_allowed: false
max_requests_per_hour: 60
min_interval_seconds: 5
notes: "Use for firmware/support facts only."
```

## 8. 建议的风险分层

### 低风险

- 官方规格页
- 官方固件页
- 官方支持页
- 官方产品公告

默认模式：

- `collect_facts`

### 中风险

- 专业评测网站
- 公开镜头数据库
- 零售价格页
- 价格聚合页

默认模式：

- `collect_metadata_only`
- `summarize_only`
- 对价格类可 `collect_facts`

### 高风险

- 社区论坛
- 社交平台帖子
- 视频平台评论区
- 用户点评区
- App 导向页面

默认模式：

- `link_only`
- `avoid`

## 9. 对本项目最重要的执行建议

1. **MVP 只做官方 facts、官方 support、专业评测摘要、价格 snapshot。**
2. **UGC 只保留主题标签和我们自己的摘要，不保留原文与用户信息。**
3. **评分解释必须可回溯到 source_item，而不是黑箱分。**
4. **每个 crawler 都要先过 `source_policy` 审核。**
5. **高风险中文社区全部延后。**
