# 中文信源采集轮次 1

Date: 2026-05-01

本轮目标：为面向中国消费者的 LensRate 建立更完整的中文信源地图，并把信源级信息导入 `Source` / `SourcePolicy`。本轮没有实现正式 crawler，没有批量抓取网页，没有进入评论区或登录区，没有保存第三方全文、用户评论、用户身份、用户图片或私有 App 数据。

## 本轮结果

- Seed source registry 从 35 个扩展到 65 个。
- 新增中文/中国相关 source 30 个。
- `audit_seed_sources --requested-by codex-cn-source-round1` 已执行。
- 审计结果：53 个允许进入 metadata/link 级后续准备，12 个被 SourcePolicyGate 阻断。
- 被阻断的主要是论坛、社区、UGC、天猫/淘宝/闲鱼等高风险 marketplace。

## 中文社区与 UGC

这些来源是评分网站的核心信号，但必须先当作高风险来源处理。当前全部只进入 source registry 和审计，不采集正文。

| Source | URL | 当前状态 | 未来允许方向 |
| --- | --- | --- | --- |
| Xitek / 色影无忌 forums | https://www.xitek.com.cn/ | draft / blocked | link_only 或 summarize_only，禁止全文/用户信息 |
| Fengniao / 蜂鸟网 forums | https://bbs.fengniao.com/ | draft / blocked | 主题级摘要，禁止帖子全文和用户信息 |
| Chiphell photography community | https://www.chiphell.com/ | draft / blocked | 登录/社区风险高，仅保留为候选 |
| Mobile01 camera community | https://www.mobile01.com/ | draft / blocked | 繁中相机社区，未来主题摘要 |
| DCFever community | https://www.dcfever.com/ | draft / blocked | 香港摄影社区/交易生态，用户内容阻断 |
| DCView camera community | https://www.dcview.com/ | draft / blocked | 繁中相机社区，未来主题摘要 |
| SMZDM photography gear posts | https://post.smzdm.com/ | draft / blocked | 购买经验/口碑主题，禁止全文与用户身份 |

## 中文测评媒体与数据库

这些来源比论坛风险低，适合先做人工/摘要级信号。当前 policy 是 `summarize_only` 或 metadata 级准备。

| Source | URL | 价值 | 允许方向 |
| --- | --- | --- | --- |
| 蜂鸟网 reviews | https://www.fengniao.com/ | 中文器材资讯、测评、论坛生态入口 | metadata + LensRate 自写摘要 |
| 色影无忌 editorial reviews | https://www.xitek.com.cn/ | 中文摄影门户与编辑内容 | metadata + 摘要，论坛另管 |
| ZOL 数码影像 | https://dc.zol.com.cn/ | 中文相机/镜头评测与产品覆盖 | metadata + 摘要 |
| ZOL Lens Database | https://lens.zol.com.cn/ | 镜头索引、报价、中文型号线索 | metadata only |
| PConline 数码相机 | https://dc.pconline.com.cn/ | 中文测评与行情内容 | metadata + 摘要 |
| 新摄影 NPhoto | https://www.nphoto.net/ | 中文摄影资讯、评测、固件信息 | metadata + 摘要 |
| 兰拓相机评测 | https://www.irentals.tech/ | 中文实验室/租赁场景评测线索 | metadata + 摘要 |
| 水映菲林 | https://www.waterimg.com/ | 中文镜头评测与推荐 | metadata + 摘要 |
| DXOMARK China lens database | https://www.dxomark.cn/lenses/ | 镜头测试数据库中文入口 | metadata only |

## 中文购物与二手市场

购物网站对中国用户很重要，但 review/Q&A、卖家、买家信息都必须挡住。当前只允许价格/库存/链接类事实，或者仅登记为高风险候选。

| Source | URL | 当前状态 | 允许方向 |
| --- | --- | --- | --- |
| JD camera and lens marketplace | https://www.jd.com/ | approved / collect_facts | 低频价格、库存、商品链接；禁止评论/Q&A |
| Tmall camera and lens marketplace | https://www.tmall.com/ | draft / blocked | 高风险，暂不抓取 |
| Taobao camera and lens marketplace | https://www.taobao.com/ | draft / blocked | 登录/反爬/UGC 风险高，暂不抓取 |
| Xianyu used camera marketplace | https://www.goofish.com/ | draft / blocked | 二手价格价值高，但登录/用户数据风险高 |
| Zhuomei / 卓美 photography store | https://www.zm7.cn/ | approved / collect_facts | 专业摄影器材零售价格事实 |
| Rayi / 锐意 photography store | http://www.rayi.cn/static/index.htm | approved / collect_facts | 专业摄影器材零售价格事实 |
| Suning camera retail | https://www.suning.com/ | approved / collect_facts | 价格/库存事实，禁止用户内容 |

## 中国官网与中文官方事实

这些来源不是“人的评价”，但适合作为事实校验层：规格、支持、固件、兼容性、国行命名、售后入口。

| Source | URL | 允许方向 |
| --- | --- | --- |
| Sony China official product/spec | https://www.sony.com.cn/ | collect_facts |
| Canon China official product/spec | https://www.canon.com.cn/ | collect_facts |
| Nikon China official product/spec | https://www.cn.nikon.com/ | collect_facts |
| Fujifilm X China official product/spec | https://www.fujifilm-x.com/zh-cn/ | collect_facts |
| Sigma China official product/spec | http://www.sigma-photo.com.cn/ | collect_facts |
| Tamron China official product/spec | https://www.tamron.com.cn/ | collect_facts |
| Panasonic China official product/spec | https://consumer.panasonic.cn/ | collect_facts |
| Leica China official product/spec | https://leica-camera.com/zh-Hans-CN | collect_facts |

## 明确排除

第一阶段不访问、不抓取、不保存：

- 小红书
- B站
- 知乎
- 百度贴吧
- 论坛评论区和回复正文
- 登录后内容
- App 私有接口
- 任何验证码、反爬、访问控制绕过路径

这些平台可以被写入未来研究 backlog，但不能进入当前自动处理链路。

## 下一步建议

1. 先做 `ReviewSummaryExtractor`，只处理已批准测评媒体的 metadata 和 LensRate 自写摘要。
2. 再做 `ChineseCommunitySignalExtractor` 接口，但默认 disabled，只允许读取人工录入的 topic labels 和 aggregate signals。
3. 购物源先做 `PriceSnapshotExtractor`，严格限制字段：价格、货币、库存、condition、商品链接、时间戳。
4. 官网页面只做规格/固件事实校验，不在 UI 中把官网事实包装成用户口碑。
