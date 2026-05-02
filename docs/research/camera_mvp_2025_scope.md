# 2025-至今相机评测 MVP 范围

更新时间：2026-05-02

范围定义：
- 只纳入 2025-01-01 到 2026-05-02 官方发布或上市的相机。
- 第一批只做机身和固定镜头相机，不做手机、不做运动相机、不做电影机。
- 每台相机必须有官方发布页或官方产品页。

## 第一批候选机型

| 品牌 | 型号 | 官方发布时间 | 初始状态 | 官方来源 |
| --- | --- | --- | --- | --- |
| Canon | PowerShot V1 | 2025-03-26 | P0 | Canon U.S.A. newsroom |
| Canon | EOS R50 V | 2025-03-26 | P0 | Canon U.S.A. newsroom |
| Nikon | Z5II | 2025-04-03 | P0 | Nikon global news |
| Fujifilm | GFX100RF | 2025-03-20 | P0 | Fujifilm X/GFX global news |
| Panasonic | Lumix S1RII | 2025-02-25 | P0 | Panasonic North America / UK |
| Panasonic | Lumix S1II | 2025-05-13 | P0 | Panasonic North America / UK |
| Panasonic | Lumix S1IIE | 2025-05-13 | P0 | Panasonic North America / UK |
| Sony | Alpha 7 V | 2025-12-02 | P0 | Sony press center / Sony China |
| OM System | OM-3 | 2025-02-06 | P1 | OM System / OM Digital Solutions release |

## 相机模型建议

建议新建 app：`cameras`

### Camera

字段：
- `brand`
- `line_name`
- `model_name`
- `normalized_name`
- `camera_type`: `mirrorless` / `compact` / `fixed_lens`
- `mount`
- `sensor_format`
- `sensor_resolution_mp`
- `sensor_technology`
- `stabilization`
- `release_date`
- `status`
- `official_msrp_amount`
- `official_msrp_currency`
- `primary_official_url`

### CameraSpec

字段：
- `camera`
- `spec_group`: `sensor` / `autofocus` / `video` / `body` / `storage` / `connectivity` / `support` / `pricing`
- `spec_key`
- `value_text`
- `value_numeric`
- `value_unit`
- `value_json`
- `source_item`
- `confidence_score`
- `observed_at`

### CameraScore

字段：
- `camera`
- `scoring_version`
- `overall_score`
- `sensor_image_score`
- `autofocus_score`
- `video_score`
- `handling_score`
- `ecosystem_score`
- `value_score`
- `user_reputation_score`
- `reliability_risk_score`
- `data_confidence_score`
- `inputs_hash`
- `computed_at`
- `notes`

## 相机评分维度

前端和用户解释层只展示四项：

```text
overall_camera_score =
  0.40 * image_quality_score
+ 0.25 * speed_score
+ 0.25 * experience_score
+ 0.10 * value_retention_score
```

其中 `value_retention_score` 不单独作为顶部评分卡展示，但会进入综合分和价格解释。

### `image_quality_score`

- 分辨率、动态范围、高感、色彩、RAW 灵活度。
- 用户解释：照片和视频底子好不好，后期空间够不够。

### `speed_score`

- 主体识别、追焦、低光对焦、连拍、缓存、开机响应、菜单响应。
- 用户解释：抓拍、拍娃、拍宠物、活动现场、体育场景跟不跟得上。

### `experience_score`

- EVF、屏幕、按键、菜单、握持、续航、重量、散热、接口、机身可靠性和系统成熟度。
- 用户解释：长期用起来顺不顺手，会不会让人烦。

### `value_retention_score`
- 发售价、当前全新价、当前二手价、同档竞品位置、跳水幅度和按发布时间校正后的保值率。
- 中国价格默认看京东全新价和闲鱼二手中位参考价。

`reliability_risk_score`
- 固件修复、兼容性问题、官方公告、召回、过热或稳定性记录。

## 实施顺序

1. 新建 `backend/data/seed_cameras_2025.yaml`。
2. 新建 `cameras` app 和模型。
3. 让 `SourceItem` 支持可选 `camera` 外键。
4. 新增相机 import seed command。
5. 新增相机评分 v0。
6. 新增 `/api/cameras/` 和 `/api/cameras/:id/`。
7. 前端 `/cameras` 从占位页改为列表页。
8. 新增相机详情页。
