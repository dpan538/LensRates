# Source Inventory

本文件是 2026-05-01 的第一轮 source discovery / feasibility scan。

- 本轮**没有**编写正式爬虫。
- 本轮**没有**批量抓取数据。
- 本轮**没有**绕过登录、验证码、反爬、App 接口或任何访问控制。
- 下面只列代表性公开页面与可行性判断，供下一轮 `source_policy` 和 crawler design 使用。

## 字段说明

- `source_type`: 数据源类型，而不是法律结论。
- `likely_available_fields`: 预估可用字段，不代表都应该采集。
- `whether robots/ToS review is needed`: 对所有非自有站点都建议为 `Yes`。
- `estimated scraping risk`: 工程+合规综合风险，不等于法律意见。
- `recommended usage`: 本项目建议的使用方式，优先级从保守到积极依次为 `avoid` / `link only` / `summarize only` / `collect metadata only` / `collect facts`。

## 1) 官方品牌参数页

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sony official lens product/spec pages | official_brand_specs | https://www.sony.com/en-ci/lenses/products/sel2470gm2 | brand, model, mount, format, focal_length, aperture, elements_groups, MTF, AF claims, dimensions, weight, filter_size | No | Yes | low | collect facts | 区域站 URL 可能不同；优先抓规格块，不抓样片和营销文案。 |
| Canon official lens product pages | official_brand_specs | https://www.usa.canon.com/shop/p/rf50mm-f1-8-stm | brand, model, mount, focal_length, aperture, min_focus_distance, max_magnification, elements_groups, filter_size, size, weight, stabilization claims | No | Yes | low | collect facts | Canon 官方商城页常带价格，但更适合作为 MSRP/官方价参考。 |
| Nikon official lens product pages | official_brand_specs | https://www.nikonusa.com/en/nikon-products/product/mirrorless-lenses/nikkor-z-50mm-f%2F1.8-s.html | brand, model, mount, format, focal_length, aperture, angle_of_view, elements_groups, special_elements, min_focus_distance, filter_size, weight | No | Yes | low | collect facts | Nikon 产品页结构化程度高，适合做基准 specs。 |
| Fujifilm official lens product pages | official_brand_specs | https://www.fujifilm-x.com/en-us/products/lenses/xf33mmf14-r-lm-wr/ | brand, model, mount, focal_length, aperture, elements_groups, special_elements, weather_resistance, AF claims, sample images, marketing highlights | No | Yes | low | collect facts | 可抽 specs 和功能要点；样片与整段营销文案不建议入库。 |
| Sigma official lens product pages | official_brand_specs | https://www.sigma-global.com/en/lenses/a024_24_70_28_ii | line, model, mount, sensor_format, lens_construction, angle_of_view, diaphragm_blades, min_focus_distance, max_magnification, dimensions, weight, accessories | No | Yes | low | collect facts | Sigma 页面经常同时包含规格、特性、MTF 与配件。 |
| Tamron official lens product pages | official_brand_specs | https://www.tamron.com/global/consumer/lenses/a063/ | model, mount, release_date, optical_construction, min_focus_distance, magnification, filter_size, dimensions, weight, coating, AF motor, moisture resistance | No | Yes | low | collect facts | 规格页与介绍页分离，适合双 extractor。 |
| Panasonic official LUMIX lens spec pages | official_brand_specs | https://help.na.panasonic.com/answers/features-and-specifications-lumix-lens-model-s-s50/ | model, mount, optical_stabilizer, focal_length, aperture, min_focus_distance, magnification, weather_resistance, filter_size, size, weight | No | Yes | low | collect facts | 北美帮助页是稳定的规格入口，适合 MVP。 |
| Leica official lens product pages | official_brand_specs | https://leica-camera.com/en-US/photography/lenses/sl/summicron-sl-35mm-f2-asph | model, mount, focal_length, aperture, elements_groups, special_glass, AF claims, min_focus_distance, use_case descriptions, dimensions/weight on subpages | No | Yes | low | collect facts | Leica 页面文字较多，结构化程度略低于 Nikon/Sigma。 |

## 2) 官方固件、支持、兼容、召回/告警页

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sony support / lens firmware pages | official_support_firmware | https://www.sony.com/electronics/support/lenses-e-mount-lenses/sel2470gm2/downloads | firmware_version, release_date, update_notes, manuals, product_alerts, warranty notices | No | Yes | low | collect facts | 非常适合做 firmware recency 和 support signals。 |
| Canon support advisories / lens support pages | official_support_firmware | https://www.usa.canon.com/support/canon-product-advisories/firmware-notice-rf-35mm-f1-8--macro-is-stm--firmware-version-2-0-0 | firmware_version, release_date, issue_description, affected_models, download_link, support notes | No | Yes | low | collect facts | Canon 的 lens firmware 常以 advisory 形式发布。 |
| Nikon Download Center product pages | official_support_firmware | https://downloadcenter.nikonimglib.com/en/products/503/NIKKOR_Z_50mm_f_18_S.html | manuals, firmware list, firmware version, released_at, compatible cameras, change log, download links | No | Yes | low | collect facts | 结构明确，适合同步 firmware 与 compatibility。 |
| Nikon individual lens firmware pages | official_support_firmware | https://downloadcenter.nikonimglib.com/en/download/fw/572.html | latest_version, change_log, supported_versions, compatible_cameras, update_steps | No | Yes | low | collect facts | 适合建立 reliability/risk features。 |
| Fujifilm lens firmware pages | official_support_firmware | https://www.fujifilm-x.com/global/support/download/firmware/lenses/gf50mmf35-r-lm-wr/ | firmware_version, last_updated, overview, bug_fix notes, update procedure | No | Yes | low | collect facts | Fujifilm 固件页通常写得很清楚，可直接提炼 issue/fix。 |
| Fujifilm compatibility pages | official_support_compatibility | https://www.fujifilm-x.com/global/support/compatibility/lenses/xf33mmf14-r-lm-wr/ | accessory_compatibility, filter/hood/cap compatibility, notes | No | Yes | low | collect facts | 适合构建 compatibility 与 accessory facts。 |
| Sigma firmware/news/support pages | official_support_firmware | https://www.sigma-global.com/en/news/2026/04/23/012110/ | firmware_version, affected_models, benefits_of_update, mount, update_method, support links | No | Yes | low | collect facts | Sigma 固件信息常先出现在 news/support 页面。 |
| Tamron lens firmware catalog | official_support_firmware | https://www.tamron.com/global/consumer/support/download/firmware/ | firmware_version, last_update, model, mount, update_information, update_method | No | Yes | low | collect facts | 适合做统一 firmware snapshot。 |
| Tamron support notices / compatibility issue pages | official_support_notice | https://www.tamron.com/global/consumer/support/news/detail/20260406165939.html | issue_type, affected_camera, affected_lens, workaround, update_status, notice_date | No | Yes | low | collect facts | 对 reliability risk 很有价值。 |
| Panasonic firmware improvements pages | official_support_firmware | https://help.na.panasonic.com/answers/s-s50-firmware-updates-improvements/ | firmware_version, release_date, improvements, supported_bodies, compatibility notes | No | Yes | low | collect facts | 结构稳定，字段明确。 |
| Leica lens firmware download pages | official_support_firmware | https://leica-camera.com/en-US/photography/cameras/sl/sl3-reporter/downloads | lens_firmware_package, release_notes, file metadata, system-wide firmware links | No | Yes | low | collect facts | Leica 的 SL 镜头固件经常绑定在机身下载页中。 |

## 3) 公开专业评测网站

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DPReview lens hub / reviews | professional_reviews | https://www.dpreview.com/products/lenses | review_title, author, published_at, lens specs, user rating, review index, comparisons, sample gallery links | No | Yes | medium | summarize only | 适合拿 review metadata 与自有摘要；不要复制全文、样片或用户评论。 |
| OpticalLimits | professional_reviews | https://opticallimits.com/ | review_title, brand/mount category, score, published_at, optical findings, handling notes | No | Yes | medium | summarize only | 有明确打分，适合做 review-derived features。 |
| LensTip | professional_reviews | https://www.lenstip.com/lenses.html | specs, review links, owner opinions count, published reviews, optical test themes | No | Yes | medium | summarize only | 站内含 user opinions；评论正文不建议入库。 |
| The Digital Picture | professional_reviews | https://www.the-digital-picture.com/Reviews/Canon-RF-50mm-F1.8-STM-Lens.aspx | review_date, updated_at, pros_cons, optical findings, focus findings, value discussion, price refs | No | Yes | medium | summarize only | 结构化程度高，但正文版权风险也高。 |
| Imaging Resource lens reviews | professional_reviews | https://www.imaging-resource.com/lenses/ | review list, updated_at, article title, lens positioning, qualitative findings | No | Yes | medium | summarize only | 可作为补充来源，不建议存全文。 |
| Photography Blog lens reviews | professional_reviews | https://www.photographyblog.com/reviews/viltrox_af_55mm_f1_8_evo_review | review_sections, sample_images, specs, rating, conclusion, rivals | No | Yes | medium | summarize only | 对 handling / conclusion 类信息有帮助。 |
| ePHOTOzine lens reviews | professional_reviews | https://www.ephotozine.com/reviews/Lenses-and-Optical-Items-42 | rating, verdict, sample_images, published_at, optical/handling/value notes | No | Yes | medium | summarize only | 适合补足更多品牌，但仍应只保留元数据与自有摘要。 |

## 4) 公开镜头规格数据库

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DPReview Lens Hub | public_lens_database | https://www.dpreview.com/products/lenses | brand, model, mount, basic_specs, comparison entries, review links, timeline | No | Yes | medium | collect metadata only | 可用于发现 lens universe 与链接关系，不建议当唯一真值。 |
| LensTip lens database | public_lens_database | https://www.lenstip.com/lenses.html | manufacturer, model, mount, style, spec blocks, review availability, owner opinion counts | No | Yes | medium | collect metadata only | 适合做 discovery 和交叉校验。 |
| AllPhotoLenses database | public_lens_database | https://allphotolenses.com/lenses | brand, model, mounts, format, price range, stabilization flag, search filters, user ratings | No | Yes | medium | collect metadata only | 含 UGC 评分与图片，MVP 只建议拿基础元数据。 |
| Xitek equipment database | public_lens_database | https://production.xitek.com/ | Chinese model names, specs, launch date, quoted MSRP, sample image links, user rating counts | No | Yes | medium-high | collect metadata only | 中文发现价值高，但页面混合样片、点评、评测，需更严格 policy。 |

## 5) 公开电商价格或价格聚合信息

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Canon official shop price pages | official_price | https://www.usa.canon.com/shop/p/rf50mm-f1-8-stm | official_price, stock_status, sku, package contents, official spec recap | No | Yes | low-medium | collect facts | 适合记录官方价/MSRP，不代表街价。 |
| B&H product pages | retailer_price | https://www.bhphotovideo.com/c/product/1601517-REG/canon_rf_50mm_f_1_8_lens.html/overview | price, strike_price, stock_status, condition, retailer sku, availability, basic specs | No | Yes | medium | collect facts | 只做低频 price snapshot；不抓 reviews/Q&A。 |
| Adorama product pages | retailer_price | https://www.adorama.com/car5018.html | price, discount, stock_status, shipping flags, sku, basic specs | No | Yes | medium | collect facts | 同样只抓价格与库存快照。 |
| Idealo price comparison pages | price_aggregator | https://www.idealo.co.uk/compare/200811869/canon-rf-50mm-f-1-8-stm.html | current_best_price, offer_count, price_history, expert_review_count, basic product specs | No | Yes | medium | collect facts | 聚合站适合做 price trend/dispersion，但要控制频率。 |

## 6) 中文摄影论坛 / 社区 / UGC 来源（仅评估风险，不建议本轮开发 crawler）

| source_name | source_type | base_url/example_url | likely_available_fields | whether login is required | whether robots/ToS review is needed | estimated scraping risk | recommended usage | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Xitek forums / 中文摄影社区 | community_forum | https://www.xitek.com.cn/ | forum threads,器材讨论, 用户点评, 样片链接, 中文型号别名 | No for some pages; partial for deeper interaction | Yes | high | link only | 社区浓度高、版权和 UGC 风险高；MVP 不做。 |
| Zhihu articles / answers | community_ugc | https://zhuanlan.zhihu.com/p/1971611220801987420 | article title, author, publish date,观点摘要, 讨论串 | Partial | Yes | high | summarize only | 可做人工选题与观点归纳，但不宜自动全文入库。 |
| Bilibili video pages | community_video | https://www.bilibili.com/video/BV1Rv4y1d7T8/ | video title, uploader, publish date, play_count, 标签, 公开简介 | No for basic page; partial for richer access | Yes | high | link only | 视频正文、弹幕、评论版权与平台规则风险高。 |
| Xiaohongshu notes | community_social | https://www.xiaohongshu.com/ | note title,作者,图片/视频, 消费导向口碑 | Often partial / app-oriented | Yes | high | avoid | 登录/设备/App 依赖明显，平台风控高，不适合 MVP。 |
| Baidu Tieba lens-related forums | community_forum | https://tieba.baidu.com/ | thread title, post replies,口碑争议点, 用户互动 | Partial | Yes | high | avoid | 论坛内容碎片化、噪声高、UGC 风险高。 |

## 初步结论

### 低风险且最值得先做

1. 官方参数页
2. 官方固件/支持/兼容页
3. 官方商城价 + 1 到 3 个公开零售价格快照

### 中风险但对产品价值高

1. 专业评测站的 `metadata + 自有摘要`
2. 公开镜头数据库的 `metadata only`

### 高风险，MVP 应暂缓

1. 中文社区全文与评论区
2. 视频平台正文、弹幕、评论
3. 社交平台帖子与用户画像

## 代表性公开来源链接

- Sony official lens/support: https://www.sony.com/electronics/support/lenses-e-mount-lenses/sel2470gm2
- Canon official product/support: https://www.usa.canon.com/shop/p/rf50mm-f1-8-stm
- Nikon official product/download center: https://www.nikonusa.com/en/nikon-products/product/mirrorless-lenses/nikkor-z-50mm-f%2F1.8-s.html
- Fujifilm official products/support: https://www.fujifilm-x.com/en-us/products/lenses/xf33mmf14-r-lm-wr/
- Sigma official lens/support: https://www.sigma-global.com/en/lenses/a024_24_70_28_ii
- Tamron official lens/support: https://www.tamron.com/global/consumer/lenses/a063/
- Panasonic official lens specs/support: https://help.na.panasonic.com/answers/features-and-specifications-lumix-lens-model-s-s50/
- Leica official lens/downloads: https://leica-camera.com/en-US/photography/lenses/sl/summicron-sl-35mm-f2-asph
- DPReview lens hub: https://www.dpreview.com/products/lenses
- OpticalLimits: https://opticallimits.com/
- LensTip: https://www.lenstip.com/lenses.html
- B&H price page example: https://www.bhphotovideo.com/c/product/1601517-REG/canon_rf_50mm_f_1_8_lens.html/overview
