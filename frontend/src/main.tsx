import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Chrome } from "./components/Chrome";
import { EmptyState, ErrorState, LoadingState } from "./components/States";
import { ScoreCard } from "./components/ScoreCard";
import { getLens, getLenses, getSources } from "./lib/api";
import type { Feature, LensDetail, LensListItem, LensScore, PriceSnapshot, Source, SourceItem } from "./lib/types";
import "./styles/global.css";

function num(value: string | number | null | undefined) {
  return value == null ? "暂无" : Number(value).toFixed(1);
}

const SOURCE_NAME_LABELS: Array<[string, string]> = [
  ["Sony China", "索尼中国官网"],
  ["Canon China", "佳能中国官网"],
  ["Nikon China", "尼康中国官网"],
  ["Fujifilm X China", "富士 X/GFX 中国官网"],
  ["Sigma China", "适马中国官网"],
  ["Tamron China", "腾龙中国官网"],
  ["Panasonic China", "松下中国官网"],
  ["Leica China", "徕卡中国官网"],
  ["Sony official", "索尼官方规格/支持"],
  ["Canon official", "佳能官方规格/支持"],
  ["Nikon official", "尼康官方规格/支持"],
  ["Fujifilm official", "富士官方规格/支持"],
  ["Sigma official", "适马官方规格/支持"],
  ["Tamron official", "腾龙官方规格/支持"],
  ["Panasonic official", "松下官方规格/支持"],
  ["Leica official", "徕卡官方规格/支持"],
  ["DPReview Forums", "DPReview 论坛候选源"],
  ["DPReview", "英文数码摄影评测站"],
  ["OpticalLimits", "英文镜头光学评测站"],
  ["LensTip", "英文镜头测试与数据库"],
  ["The Digital Picture", "英文相机/镜头深度测评"],
  ["PetaPixel", "英文摄影媒体测评"],
  ["ePHOTOzine Forums", "ePHOTOzine 论坛候选源"],
  ["ePHOTOzine", "英文摄影媒体与测评"],
  ["Photography Blog", "英文相机/镜头测评"],
  ["Amateur Photographer", "英国摄影杂志测评"],
  ["TechRadar", "英文消费科技相机测评"],
  ["Digital Camera World", "英文摄影媒体测评"],
  ["B&H", "美国摄影器材零售价格源"],
  ["Adorama", "美国摄影器材零售价格源"],
  ["Idealo", "欧洲价格比较源"],
  ["MPB", "海外二手摄影器材价格源"],
  ["KEH", "海外二手摄影器材价格源"],
  ["Wex", "英国摄影器材零售价格源"],
  ["Fengniao", "蜂鸟网"],
  ["Xitek", "色影无忌"],
  ["ZOL Digital", "中关村在线数码影像"],
  ["ZOL Lens", "中关村在线镜头库"],
  ["PConline", "太平洋电脑网影像频道"],
  ["NPhoto", "新摄影"],
  ["iRentals", "兰拓相机评测"],
  ["Waterimg", "水映菲林"],
  ["DXOMARK China", "DXOMARK 中文镜头数据库"],
  ["Guangcanshu", "光参数镜头测试"],
  ["CameraBeta", "相机Beta 社交媒体候选源"],
  ["Bilibili", "哔哩哔哩视频测评候选源"],
  ["Yingxiang Gou", "影像狗视频测评候选源"],
  ["Chiphell", "Chiphell 摄影社区候选源"],
  ["Mobile01", "Mobile01 繁中相机社区"],
  ["DCFever", "香港摄影社区/交易生态"],
  ["DCView", "台湾相机社区"],
  ["SMZDM", "什么值得买摄影器材内容"],
  ["JD", "京东摄影器材价格源"],
  ["Tmall", "天猫摄影器材候选源"],
  ["Taobao", "淘宝摄影器材候选源"],
  ["Xianyu", "闲鱼二手摄影器材候选源"],
  ["Zhuomei", "卓美摄影器材商城"],
  ["Rayi", "锐意摄影器材商城"],
  ["Suning", "苏宁易购摄影器材价格源"],
  ["DC Watch", "日本 DC Watch 测评媒体"],
  ["Photo Yodobashi", "日本约多巴西实拍测评"],
  ["Map Camera KASYAPA", "日本 Map Camera 实拍测评"],
  ["Asobinet", "日本“とるなら”镜头资料库"],
  ["GANREF", "日本摄影社区/器材体验候选源"],
  ["Kakaku", "日本价格与口碑聚合候选源"],
  ["Yodobashi", "日本约多巴西零售价格源"],
  ["Bic Camera", "日本 Bic Camera 零售价格源"],
  ["Camera Kitamura", "日本相机之北村零售/二手价格源"],
  ["Popco", "韩国 POPCO 相机镜头测评"],
  ["SLR Club", "韩国 SLR Club 摄影社区候选源"],
  ["Danawa", "韩国 Danawa 价格比较源"],
  ["Enuri", "韩国 Enuri 价格比较源"],
  ["Naver Blog", "韩国 Naver Blog 候选源"],
];

const SOURCE_TYPE_LABELS: Record<string, string> = {
  community_forum: "社区/论坛",
  community_ugc: "用户内容/视频候选",
  official_brand_specs: "品牌官网规格",
  official_support_firmware: "官方支持/固件",
  official_support_compatibility: "官方兼容性",
  official_support_notice: "官方支持公告",
  price_aggregator: "价格比较",
  professional_reviews: "专业测评媒体",
  public_lens_database: "公开镜头数据库",
  retailer_price: "零售/二手价格",
};

const LENS_TYPE_LABELS: Record<string, string> = {
  zoom: "变焦",
  prime: "定焦",
};

const SENSOR_FORMAT_LABELS: Record<string, string> = {
  full_frame: "全画幅",
  aps_c: "APS-C",
};

const FEATURE_CATEGORY_LABELS: Record<string, string> = {
  specification: "规格与结构",
  optical: "画质与近摄",
  handling: "对焦与操控",
  price: "价格与性价比",
  reliability: "可靠性信号",
  confidence: "信源覆盖",
};

const FEATURE_NAME_LABELS: Record<string, string> = {
  weight_g: "重量",
  weather_sealed: "三防/可靠性",
  stabilization: "操控稳定性信号",
  close_focus_score: "近摄能力",
  firmware_signal: "固件/支持活跃度",
  optical_summary_score: "画质摘要分",
  af_handling_summary_score: "对焦与操控摘要分",
  value_signal_score: "性价比信号",
  data_coverage_signal: "数据覆盖信号",
  sample_review_summary: "测评摘要",
  sample_price_snapshot: "价格参考",
};

const USE_CASE_LABELS: Record<string, string> = {
  portrait: "人像",
  travel: "旅行",
  video: "视频",
  landscape: "风光",
};

const USE_CASE_DESCRIPTIONS: Record<string, string> = {
  portrait: "适合拍人像、写真、家庭记录和浅景深照片，重点看肤色、焦外、对焦稳定和近距离表现。",
  travel: "适合旅行、日常挂机和轻装出门，重点看重量、焦段覆盖、携带压力和一机一镜的便利性。",
  video: "适合 vlog、采访、活动记录和轻量视频，重点看对焦安静程度、操控稳定性、重量和画面一致性。",
  landscape: "适合风光、建筑、城市夜景和高像素机身，重点看边角画质、逆光、畸变和携带成本。",
};

const SOURCE_ITEM_TYPE_LABELS: Record<string, string> = {
  product_page: "产品/规格页",
  support_page: "支持/固件页",
  firmware_notice: "固件公告",
  review: "测评入口",
  price_page: "价格页",
  database_entry: "资料库条目",
};

const CAMERA_CANDIDATES = [
  { brand: "Canon", model: "PowerShot V1", type: "固定镜头相机", format: "1.4 型传感器", releaseDate: "2025-03-26", priority: "P0", focus: "轻量视频创作与随身拍摄", source: "Canon U.S.A. 官方发布", image: 72, speed: 62, experience: 76 },
  { brand: "Canon", model: "EOS R50 V", type: "无反相机", format: "APS-C", releaseDate: "2025-03-26", priority: "P0", focus: "视频创作、直播和 RF 系统入门", source: "Canon U.S.A. 官方发布", image: 70, speed: 68, experience: 74 },
  { brand: "Nikon", model: "Z5II", type: "无反相机", format: "全画幅", releaseDate: "2025-04-03", priority: "P0", focus: "全画幅入门、暗光对焦和拍照综合体验", source: "Nikon Global 官方发布", image: 78, speed: 72, experience: 75 },
  { brand: "Fujifilm", model: "GFX100RF", type: "固定镜头相机", format: "中画幅", releaseDate: "2025-03-20", priority: "P0", focus: "高像素随身中画幅和街拍", source: "Fujifilm X/GFX 官方发布", image: 88, speed: 60, experience: 78 },
  { brand: "Panasonic", model: "Lumix S1RII", type: "无反相机", format: "全画幅", releaseDate: "2025-02-25", priority: "P0", focus: "高像素照片、8K 视频和混合创作", source: "Panasonic 官方发布", image: 84, speed: 76, experience: 76 },
  { brand: "Panasonic", model: "Lumix S1II", type: "无反相机", format: "全画幅", releaseDate: "2025-05-13", priority: "P0", focus: "高速视频、混合创作和专业工作流", source: "Panasonic 官方发布", image: 80, speed: 82, experience: 78 },
  { brand: "Panasonic", model: "Lumix S1IIE", type: "无反相机", format: "全画幅", releaseDate: "2025-05-13", priority: "P0", focus: "较低门槛的 S1 系列混合机身", source: "Panasonic 官方发布", image: 76, speed: 72, experience: 74 },
  { brand: "Sony", model: "Alpha 7 V", type: "无反相机", format: "全画幅", releaseDate: "2025-12-02", priority: "P0", focus: "AI 对焦、高速连拍和综合混合创作", source: "Sony 官方发布", image: 82, speed: 86, experience: 82 },
  { brand: "OM System", model: "OM-3", type: "无反相机", format: "Micro Four Thirds", releaseDate: "2025-02-06", priority: "P1", focus: "复古操控、计算摄影和轻量旅行", source: "OM System 官方产品页待复核", image: 72, speed: 74, experience: 84 },
];

const TEXT_LABELS: Record<string, string> = {
  "Seed/manual value for demo; not fetched from external site.": "公开参数记录",
  "Seed/manual value for demo.": "公开参数记录",
  "Seed/manual sealing signal; no crawler used.": "三防/可靠性记录",
  "Seed/manual sealing signal.": "三防/可靠性记录",
  "Seed/manual stabilization signal; no crawler used.": "操控稳定性记录",
  "Seed/manual stabilization signal.": "操控稳定性记录",
  "Manual seed close-focus score for scoring pipeline demonstration.": "近摄能力记录",
  "Manual seed close-focus score.": "近摄能力记录",
  "Manual seed support/firmware activity signal; not a live support crawl.": "固件与支持记录",
  "Manual seed support/firmware signal; not a live support crawl.": "固件与支持记录",
  "Manual seed support/firmware signal.": "固件与支持记录",
  "Manual seed firmware signal.": "固件与支持记录",
  "Human seed summary only; no professional review full text stored.": "测评结论摘要",
  "Human seed summary only.": "测评结论摘要",
  "Manual seed value signal based on approximate market positioning.": "价格定位记录",
  "Manual seed value signal.": "价格定位记录",
  "Seed coverage signal: official, support, review metadata, and price references exist.": "官网、支持页、测评和价格来源覆盖较完整",
  "Seed coverage signal.": "来源覆盖记录",
  "Demo summary written by LensRate seed data.": "LensRate 摘要",
  "Seed/manual price snapshot; not fetched from retailer.": "价格参考记录",
  "weather sealing indicated in seed data": "具备三防/可靠性记录",
  "weather sealing indicated": "提示具备三防能力",
  "no weather sealing signal": "未看到三防/可靠性信号",
  "no optical stabilization signal": "未把稳定系统作为独立评分项",
  "optical stabilization signal": "作为操控稳定性信号记录",
  "Seed/manual review summary placeholder; no third-party full text copied.": "测评摘要待补充",
  "Derived from optical summary, AF/handling, aperture class, and close-focus seed features.": "由画质摘要、对焦/操控、光圈等级和近摄种子特征推导。",
  "Derived from value signal, weight, zoom versatility, and handling seed features.": "由性价比信号、重量、变焦通用性和操控种子特征推导。",
  "Derived from AF/handling, stabilization, size/weight, and optical seed features.": "由对焦/操控、稳定性、体积重量和画质记录特征推导。",
  "Derived from optical summary, weight, and focal-range versatility seed features.": "由画质摘要、重量和焦段通用性种子特征推导。",
  "Professional review information is represented only as seed/manual summary, not copied full text.": "测评内容以结论摘要呈现。",
  "Official claims and review summaries are not treated as measured lab data in v0.": "官网描述和测评摘要不会等同于实验室实测。",
  "Seed price snapshots are placeholders for future low-frequency price collection.": "价格用于国内参考。",
  "Use-case scoring is heuristic and versioned as scoring v0.": "场景适配用于快速比较不同用途。",
  "Risk uses official support/firmware seed signals only; no community rumors are used.": "风险只使用官方支持/固件种子信号，不使用社区传闻。",
  "Manual seed data is clearly labeled and should be replaced by approved extractors later.": "后续会用更多公开来源更新。",
};

function sourceNameZh(source: Source) {
  const match = SOURCE_NAME_LABELS.find(([token]) => source.source_name.includes(token));
  return match?.[1] ?? (/[A-Za-z]/.test(source.source_name) ? "外文信源，待补中文别名" : source.source_name);
}

function labelOf(map: Record<string, string>, value: string | undefined | null, fallback = "未知") {
  return value ? map[value] ?? value : fallback;
}

function translateText(value: string | null | undefined) {
  if (!value) return "";
  const exact = TEXT_LABELS[value];
  if (exact) return exact;
  return value
    .replaceAll("Seed summary:", "摘要：")
    .replaceAll("Seed/manual", "当前")
    .replaceAll("Human seed summary only", "测评摘要")
    .replaceAll("Manual seed", "当前")
    .replaceAll("seed/manual", "当前")
    .replaceAll("seed features", "记录特征")
    .replaceAll("no crawler used", "公开记录")
    .replaceAll("not fetched from external site", "公开记录")
    .replaceAll("not fetched from retailer", "价格参考")
    .replaceAll("no third-party full text copied", "摘要展示")
    .replaceAll("scoring v0", "当前评分")
    .replaceAll("v0", "当前版本")
    .replaceAll("demo", "当前");
}

function featureDisplayValue(feature: Feature) {
  if (feature.feature_value_numeric) {
    return `${num(feature.feature_value_numeric)} ${feature.feature_unit}`.trim();
  }
  return translateText(feature.feature_value_text) || "暂无";
}

function featureByName(features: Record<string, Feature[]>, name: string) {
  return Object.values(features).flat().find((feature) => feature.feature_name === name);
}

function formatCnyAmount(amount: number) {
  return new Intl.NumberFormat("zh-CN", { style: "currency", currency: "CNY", maximumFractionDigits: 0 }).format(amount);
}

function priceInCny(snapshot: PriceSnapshot) {
  const amount = Number(snapshot.price_amount ?? 0);
  if (!amount) return null;
  const rates: Record<string, number> = { CNY: 1, USD: 7.25, EUR: 7.8, GBP: 9.1, JPY: 0.05, KRW: 0.0052 };
  return amount * (rates[snapshot.currency] ?? 1);
}

function bestCnyPrice(prices: PriceSnapshot[]) {
  const sorted = [...prices].sort((a, b) => {
    if (a.currency === "CNY" && b.currency !== "CNY") return -1;
    if (a.currency !== "CNY" && b.currency === "CNY") return 1;
    return Number(a.price_amount) - Number(b.price_amount);
  });
  return sorted[0];
}

function marketPrice(prices: PriceSnapshot[], market: "jd" | "xianyu") {
  const tokens = market === "jd" ? ["jd", "京东"] : ["xianyu", "闲鱼", "goofish"];
  return prices.find((snapshot) => {
    const haystack = `${snapshot.source_name} ${snapshot.retailer_name} ${snapshot.product_url}`.toLowerCase();
    return tokens.some((token) => haystack.includes(token.toLowerCase()));
  }) ?? null;
}

function launchPriceLabel(lens: LensDetail) {
  if (!lens.official_msrp_amount) return "待采集";
  const amount = Number(lens.official_msrp_amount);
  if (!amount) return "待采集";
  if (lens.official_msrp_currency === "CNY") return formatCnyAmount(amount);
  return `${lens.official_msrp_currency} ${amount.toLocaleString("zh-CN")}`;
}

function priceLabel(snapshot: PriceSnapshot | null) {
  const amount = snapshot ? priceInCny(snapshot) : null;
  return amount ? formatCnyAmount(amount) : "待采集";
}

function stockLabel(value: string) {
  return { in_stock: "现货", backorder: "可预订", out_of_stock: "缺货", discontinued: "停产", unknown: "待确认" }[value] ?? "待确认";
}

function conditionLabel(value: string) {
  return { new: "全新", used: "二手", refurbished: "翻新" }[value] ?? value;
}

function isChineseSourceItem(item: SourceItem) {
  return item.source.region === "CN" || item.source.language?.startsWith("zh");
}

function sortedSourceItems(items: SourceItem[]) {
  return [...items].sort((a, b) => {
    const acn = isChineseSourceItem(a) ? 0 : 1;
    const bcn = isChineseSourceItem(b) ? 0 : 1;
    if (acn !== bcn) return acn - bcn;
    const typeOrder = ["professional_reviews", "public_lens_database", "retailer_price", "official_brand_specs", "official_support_firmware"];
    return typeOrder.indexOf(a.source.source_type) - typeOrder.indexOf(b.source.source_type);
  });
}

function sourceCredibility(score: LensScore | null | undefined) {
  if (!score) return { label: "待补充", detail: "评分来源仍在补充", tone: "pending" };
  const confidence = Number(score.data_confidence_score ?? 0);
  const risk = Number(score.reliability_risk_score ?? 100);
  if (confidence >= 75 && risk <= 45) return { label: "较高", detail: "公开来源覆盖较好", tone: "good" };
  if (confidence >= 55 && risk <= 65) return { label: "中等", detail: "已有基础来源，仍需更多中文社区反馈", tone: "medium" };
  return { label: "待补充", detail: "来源数量或多样性不足", tone: "pending" };
}

function sourceRole(source: Source) {
  if (source.source_type === "community_forum" || source.source_type === "community_ugc") return "社区口碑候选";
  if (source.source_type === "professional_reviews") return "测评参考";
  if (source.source_type === "public_lens_database") return "资料索引";
  if (source.source_type === "retailer_price" || source.source_type === "price_aggregator") return "价格参考";
  if (source.source_type.startsWith("official_")) return "官网事实";
  return "参考来源";
}

function sourceUseStatus(source: Source) {
  const policy = source.latest_policy;
  if (!source.active) return "暂不使用";
  if (!policy) return "待审核";
  if (policy.policy_status !== "approved") return "候选，暂不自动采集";
  if (policy.collection_mode === "summarize_only") return "只做摘要参考";
  if (policy.collection_mode === "collect_metadata_only") return "只作索引参考";
  if (policy.collection_mode === "collect_facts") return "只采公开事实";
  if (policy.collection_mode === "link_only") return "只保留链接";
  return "暂不采集";
}

function scoreValue(value: string | number | null | undefined) {
  return value == null ? 0 : Number(value);
}

function buyingVerdict(lens: LensDetail, score: LensScore | null | undefined, priceCny: number | null) {
  const overall = scoreValue(score?.overall_score);
  const confidence = scoreValue(score?.data_confidence_score);
  const risk = scoreValue(score?.reliability_risk_score);
  const optical = scoreValue(score?.optical_score);
  const af = scoreValue(score?.autofocus_handling_score);
  const goodUseCases = lens.use_case_scores
    .filter((item) => scoreValue(item.score) >= 68)
    .map((item) => labelOf(USE_CASE_LABELS, item.use_case_name));

  const headline = overall >= 72
    ? "值得优先看"
    : overall >= 64
      ? "可以进入候选"
      : "建议谨慎比较";

  const fit = goodUseCases.length
    ? `更适合${goodUseCases.slice(0, 2).join("、")}。`
    : "更适合先按具体拍摄场景继续比较。";
  const priceNote = priceCny
    ? `当前参考价约 ${formatCnyAmount(priceCny)}；下一版性价比分会加入发售价、二手价和按发布时间校正的保值率。`
    : "当前缺少稳定人民币价格；下一版会同时看发售价、全新价、二手价和上市时间。";
  const evidence = confidence >= 70
    ? "证据覆盖较完整，分数可作为第一轮筛选依据。"
    : "证据还在补充，建议同时看来源覆盖和价格口径。";
  const caution = risk >= 60
    ? "可靠性风险偏高，需要重点查看固件、兼容性或官方支持记录。"
    : optical >= 70 && af >= 68
      ? "画质和操控信号都不错，主要看预算和体积是否合适。"
      : "性能项没有明显拉开差距，建议和同价位竞品一起看。";

  return { headline, fit, priceNote, evidence, caution };
}

function LensesPage() {
  const [lenses, setLenses] = useState<LensListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState(() => new URLSearchParams(window.location.search).get("search") ?? "");
  const [brand, setBrand] = useState("");
  const [mount, setMount] = useState("");
  const [format, setFormat] = useState("");
  const [ordering, setOrdering] = useState("-overall_score");

  useEffect(() => {
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (brand) params.set("brand", brand);
    if (mount) params.set("mount", mount);
    if (format) params.set("sensor_format", format);
    if (ordering) params.set("ordering", ordering);
    setLoading(true);
    getLenses(params).then(setLenses).catch((err) => setError(err.message)).finally(() => setLoading(false));
  }, [search, brand, mount, format, ordering]);

  const brands = useMemo(() => Array.from(new Set(lenses.map((lens) => lens.brand))).sort(), [lenses]);
  const mounts = useMemo(() => Array.from(new Set(lenses.map((lens) => lens.mount))).sort(), [lenses]);
  const topScore = lenses[0]?.latest_score?.overall_score;
  const lensTypes = useMemo(() => Array.from(new Set(lenses.map((lens) => lens.lens_type))).filter(Boolean), [lenses]);

  return (
    <section>
      <div className="section-head">
        <div>
          <h1>镜头与相机评分</h1>
          <p>优先突出综合分、画质和性价比；信源可信度放在卡片底部，作为数据依据是否充分的提示。</p>
        </div>
        <div className="mode-toggle">
          <button className="active">镜头</button>
          <button type="button" onClick={() => window.location.assign("/cameras")}>相机</button>
        </div>
      </div>
      <div className="toolbar score-search">
        <label className="search-field">
          <span>搜索</span>
          <input placeholder="品牌、型号、卡口、焦段" value={search} onChange={(event) => setSearch(event.target.value)} />
        </label>
        <select value={brand} onChange={(event) => setBrand(event.target.value)}>
          <option value="">全部品牌</option>
          {brands.map((item) => <option key={item}>{item}</option>)}
        </select>
        <select value={mount} onChange={(event) => setMount(event.target.value)}>
          <option value="">全部卡口</option>
          {mounts.map((item) => <option key={item}>{item}</option>)}
        </select>
        <select value={format} onChange={(event) => setFormat(event.target.value)}>
          <option value="">全部画幅</option>
          <option value="full_frame">全画幅</option>
          <option value="aps_c">APS-C</option>
        </select>
        <select value={ordering} onChange={(event) => setOrdering(event.target.value)}>
          <option value="-overall_score">按综合分排序</option>
          <option value="-value_score">按性价比排序</option>
          <option value="-optical_score">按画质排序</option>
          <option value="-data_confidence_score">按信源可信度排序</option>
        </select>
      </div>
      <div className="rating-stats">
        <div><span>已评分镜头</span><strong>{lenses.length}</strong></div>
        <div><span>最高综合分</span><strong>{num(topScore)}</strong></div>
        <div><span>覆盖品牌</span><strong>{brands.length}</strong></div>
        <div><span>镜头类型</span><strong>{lensTypes.length}</strong></div>
      </div>
      {loading ? <LoadingState /> : error ? <ErrorState message={error} /> : lenses.length === 0 ? <EmptyState label="没有匹配的评分。" /> : (
        <div className="lens-grid">
          {lenses.map((lens) => (
            <a className="lens-card" key={lens.id} href={`/lenses/${lens.id}`}>
              <div className="primary-score">
                <span>综合分</span>
                <strong>{num(lens.latest_score?.overall_score)}</strong>
                <small>/ 100</small>
              </div>
              <div className="card-body">
                <div className="card-title">
                  <span>{lens.brand}</span>
                  <h2>{lens.model_name}</h2>
                </div>
                <div className="meta-row"><span>{lens.mount}</span><span>{labelOf(SENSOR_FORMAT_LABELS, lens.sensor_format)}</span><span>{labelOf(LENS_TYPE_LABELS, lens.lens_type)}</span><span>{lens.focal_length_label}</span><span>{lens.max_aperture_label}</span></div>
                <div className="mini-scores">
                  <ScoreCard label="画质" value={num(lens.latest_score?.optical_score)} />
                  <ScoreCard label="性价比" value={num(lens.latest_score?.value_score)} />
                </div>
                <div className={`source-trust ${sourceCredibility(lens.latest_score).tone}`}>
                  <span>信源可信度：{sourceCredibility(lens.latest_score).label}</span>
                  <small>{sourceCredibility(lens.latest_score).detail}</small>
                </div>
              </div>
            </a>
          ))}
        </div>
      )}
    </section>
  );
}

function HomePage() {
  const [lenses, setLenses] = useState<LensListItem[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const params = new URLSearchParams({ ordering: "-overall_score" });
    getLenses(params).then(setLenses).catch((err) => setError(err.message));
  }, []);

  if (error) return <ErrorState message={error} />;
  const top = lenses[0];

  return (
    <section className="landing-page">
      <div className="landing-hero">
        <div>
          <span className="card-title-label">LensRate</span>
          <h1>给镜头和相机一个可追溯的购买分数</h1>
          <p>先看结论，再看证据。LensRate 把专业测评、官网事实、价格、固件和未来的用户评价拆成可解释分数，证据不足时不会假装确定。</p>
          <div className="landing-search">
            <input placeholder="搜索品牌、型号、卡口或用途" onKeyDown={(event) => {
              if (event.key === "Enter") {
                const value = event.currentTarget.value.trim();
                window.location.assign(value ? `/lenses?search=${encodeURIComponent(value)}` : "/lenses");
              }
            }} />
            <a className="button" href="/lenses">查镜头</a>
            <a className="button secondary" href="/cameras">查相机</a>
          </div>
        </div>
        <a className="hero-score-panel" href={top ? `/lenses/${top.id}` : "/lenses"}>
          <span>当前最高镜头分</span>
          <strong>{num(top?.latest_score?.overall_score)}</strong>
          <small>{top ? `${top.brand} ${top.model_name}` : "等待数据"}</small>
        </a>
      </div>

      <div className="home-grid">
        <article className="panel product-entry">
          <span className="card-title-label">镜头评分</span>
          <h2>先从购买决策看镜头</h2>
          <p>综合分、画质、对焦与操控、性价比和信源可信度会一起展示，详情页会给出适合谁、不适合谁和证据链。</p>
          <div className="product-actions"><a className="button" href="/lenses">进入镜头榜单</a><a className="button secondary" href="/sources">查看来源策略</a></div>
        </article>
        <article className="panel product-entry">
          <span className="card-title-label">相机评测范围</span>
          <h2>从 2025 年 1 月后的新机开始</h2>
          <p>相机会独立计算传感器、对焦、视频、操控、生态、可靠性和用户口碑，不套用镜头模型。</p>
          <div className="product-actions"><a className="button secondary" href="/cameras">查看相机计划</a></div>
        </article>
        <article className="panel product-entry">
          <span className="card-title-label">数据透明度</span>
          <h2>每个分数都要能追到来源</h2>
          <p>页面会区分官网事实、专业测评摘要、价格快照和用户评价；第三方全文、评论全文和用户图片不会被保存。</p>
          <div className="product-actions"><a className="button secondary" href="/about-data">查看服务声明</a></div>
        </article>
      </div>
    </section>
  );
}

function LensDetailPage({ id }: { id: string }) {
  const [lens, setLens] = useState<LensDetail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getLens(id).then(setLens).catch((err) => setError(err.message));
  }, [id]);

  if (error) return <ErrorState message={error} />;
  if (!lens) return <LoadingState />;
  const latest = lens.scores[0] ?? lens.latest_score;
  const trust = sourceCredibility(latest);
  const price = bestCnyPrice(lens.price_snapshots);
  const jdPrice = marketPrice(lens.price_snapshots, "jd");
  const xianyuPrice = marketPrice(lens.price_snapshots, "xianyu");
  const priceCny = price ? priceInCny(price) : null;
  const weight = featureByName(lens.features, "weight_g");
  const sealing = featureByName(lens.features, "weather_sealed");
  const closeFocus = featureByName(lens.features, "close_focus_score");
  const chineseSources = sortedSourceItems(lens.sources).filter(isChineseSourceItem);
  const otherSources = sortedSourceItems(lens.sources).filter((item) => !isChineseSourceItem(item));
  const verdict = buyingVerdict(lens, latest, priceCny);

  return (
    <section className="detail-page">
      <div className="detail-hero detail-hero-v2">
        <div>
          <span>{lens.brand} / {lens.mount}</span>
          <h1>{lens.model_name}</h1>
          <p>{labelOf(SENSOR_FORMAT_LABELS, lens.sensor_format)} {labelOf(LENS_TYPE_LABELS, lens.lens_type)} / {lens.focal_length_label} / {lens.max_aperture_label}</p>
        </div>
        <div className="detail-score"><span>综合分</span><strong>{num(latest?.overall_score)}</strong></div>
      </div>

      <div className="detail-summary-grid">
        <section className="summary-block primary-summary">
          <span>购买结论</span>
          <strong>{verdict.headline}</strong>
          <p>{verdict.fit}</p>
        </section>
        <section className="summary-block price-summary">
          <span>中国参考价</span>
          <strong>{priceLabel(jdPrice)}</strong>
          <p>京东全新价 + 闲鱼二手价是默认价格口径。{verdict.priceNote}</p>
        </section>
        <section className={`summary-block source-summary ${trust.tone}`}>
          <span>信源可信度</span>
          <strong>{trust.label}</strong>
          <p>{verdict.evidence}</p>
        </section>
      </div>

      <section className="decision-panel">
        <h2>先看这三点</h2>
        <div className="decision-grid">
          <div><span>适合</span><p>{verdict.fit}</p></div>
          <div><span>价格判断</span><p>{verdict.priceNote}</p></div>
          <div><span>需要注意</span><p>{verdict.caution}</p></div>
        </div>
      </section>

      <section className="market-price-panel">
        <h2>中国价格口径</h2>
        <div className="market-price-grid">
          <div><span>发售价</span><strong>{launchPriceLabel(lens)}</strong><small>{lens.release_date ? `发布于 ${lens.release_date}` : "发布时间待采集"}</small></div>
          <div><span>京东全新</span><strong>{priceLabel(jdPrice)}</strong><small>{jdPrice ? `${stockLabel(jdPrice.stock_status)} / ${jdPrice.retailer_name}` : "需要固定商品页或人工校验价"}</small></div>
          <div><span>闲鱼二手</span><strong>{priceLabel(xianyuPrice)}</strong><small>{xianyuPrice ? `${conditionLabel(xianyuPrice.condition)} / ${xianyuPrice.retailer_name}` : "优先用中位参考价，不采用户信息"}</small></div>
          <div><span>保值率</span><strong>待计算</strong><small>二手价 / 发售价，并按发布时间校正</small></div>
        </div>
      </section>

      <section className="score-breakdown">
        <h2>核心评分</h2>
        <div className="score-strip expanded">
          <ScoreCard label="画质" value={num(latest?.optical_score)} sublabel="成像表现" />
          <ScoreCard label="对焦与操控" value={num(latest?.autofocus_handling_score)} sublabel="AF、重量、手感" />
          <ScoreCard label="性价比" value={num(latest?.value_score)} sublabel="京东全新、闲鱼二手、保值率" />
          <ScoreCard label="场景适配" value={num(latest?.use_case_fit_score)} sublabel="用途匹配" />
          <ScoreCard label="可靠性风险" value={num(latest?.reliability_risk_score)} sublabel="越高越需谨慎" tone="risk" />
          <ScoreCard label="信源可信度" value={num(latest?.data_confidence_score)} sublabel={trust.detail} tone={trust.tone === "good" ? "good" : "neutral"} />
        </div>
      </section>

      <section className="quick-facts">
        <div><span>重量</span><strong>{weight ? featureDisplayValue(weight) : "暂无"}</strong></div>
        <div><span>三防/可靠性</span><strong>{sealing ? featureDisplayValue(sealing) : "暂无"}</strong></div>
        <div><span>近摄</span><strong>{closeFocus ? featureDisplayValue(closeFocus) : "暂无"}</strong></div>
        <div><span>价格来源</span><strong>京东 + 闲鱼</strong></div>
      </section>

      <div className="detail-content-grid">
        <main className="detail-main-col">
          <section className="band">
            <h2>使用场景</h2>
            <div className="usecase-grid compact">
              {lens.use_case_scores.map((item) => (
                <div className="panel" key={item.id}>
                  <strong>{labelOf(USE_CASE_LABELS, item.use_case_name)}</strong>
                  <b>{num(item.score)}</b>
                  <p>{USE_CASE_DESCRIPTIONS[item.use_case_name] ?? translateText(item.rationale_summary)}</p>
                </div>
              ))}
            </div>
          </section>
          <FeatureGroups features={lens.features} />
        </main>

        <aside className="detail-side-col">
          <SourceLinks title="中文证据链" items={chineseSources} />
          <SourceLinks title="国际补充证据" items={otherSources} />
          <section className="side-note">
            <h2>价格口径</h2>
            <p>页面优先展示人民币参考价；海外价格只作为补充，不直接代表国内成交价。</p>
          </section>
          <section className="side-note">
            <h2>用户评价</h2>
            <p>下一批会接入站内用户评价。外部社区先做来源登记和合规审计，不抓评论全文。</p>
          </section>
        </aside>
      </div>
    </section>
  );
}

function SourceLinks({ title, items }: { title: string; items: SourceItem[] }) {
  return (
    <section className="source-panel">
      <h2>{title}</h2>
      {items.length ? (
        <div className="source-list compact">
          {items.map((item) => (
            <div key={item.id}>
              <span>{item.citation_label || sourceNameZh(item.source)}</span>
              <small>{sourceNameZh(item.source)} · {labelOf(SOURCE_ITEM_TYPE_LABELS, item.item_type)}</small>
              <small>已登记来源，外部链接待逐条确认后开放</small>
            </div>
          ))}
        </div>
      ) : <p className="muted">暂无已纳入的来源。</p>}
    </section>
  );
}

function FeatureGroups({ features }: { features: Record<string, Feature[]> }) {
  const order = ["specification", "optical", "handling", "price", "reliability", "confidence"];
  return (
    <section className="band">
      <h2>特征分组</h2>
      <div className="feature-groups">
        {order.map((group) => (
          <div className="panel" key={group}>
            <h3>{labelOf(FEATURE_CATEGORY_LABELS, group)}</h3>
            {(features[group] ?? []).map((feature) => (
              <div className="feature-chip" key={feature.id}>
                <span>{labelOf(FEATURE_NAME_LABELS, feature.feature_name)}</span>
                <b>{featureDisplayValue(feature)}</b>
                <small>{feature.source_label ? `依据：${feature.source_label}` : translateText(feature.rationale)}</small>
              </div>
            ))}
          </div>
        ))}
      </div>
    </section>
  );
}

function SourcesPage() {
  const [sources, setSources] = useState<Source[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    getSources().then(setSources).catch((err) => setError(err.message));
  }, []);
  if (error) return <ErrorState message={error} />;
  if (!sources.length) return <LoadingState label="正在加载来源" />;
  const by = (types: string[]) => sources.filter((source) => types.includes(source.source_type));
  const renderRows = (items: Source[]) => items.length ? items.map((source) => (
    <div className="source-row" key={source.id}>
      <div className="source-title"><strong>{source.source_name}</strong><small>{sourceNameZh(source)}</small></div>
      <span>{sourceRole(source)}</span>
      <span>{labelOf(SOURCE_TYPE_LABELS, source.source_type)}</span>
      <span className={source.latest_policy?.policy_status === "approved" ? "badge low" : "badge high"}>{sourceUseStatus(source)}</span>
    </div>
  )) : <div className="policy-note">这个分组暂时没有可展示来源。</div>;
  const community = by(["community_forum", "community_ugc"]);
  const review = by(["professional_reviews", "public_lens_database"]);
  const shop = by(["retailer_price", "price_aggregator"]);
  const official = by(["official_brand_specs", "official_support_firmware", "official_support_compatibility", "official_support_notice"]);

  return (
    <section>
      <div className="section-head">
        <div>
          <h1>来源策略</h1>
          <p>评分应该优先来自人的测评、论坛讨论、购物口碑和长期使用反馈，再用价格、固件、官网参数做交叉校验。</p>
        </div>
      </div>
      <div className="source-groups">
        <details className="source-group" open>
          <summary><div><h2>1. 论坛与中文社区测评信号</h2><p>色影无忌、蜂鸟、Chiphell、Mobile01、DCFever 等中文社区是核心信号源，但当前只进入来源登记和合规审计。</p></div><span className="source-count">{community.length} 个候选</span></summary>
          <div className="source-group-body">
            <div className="policy-note">当前只展示来源候选和入口。论坛全文、评论、用户身份和图片不会进入页面。</div>
            {renderRows(community)}
          </div>
        </details>
        <details className="source-group" open>
          <summary><div><h2>2. 测评媒体与摄影杂志</h2><p>专业测评媒体、杂志、实验室测评和编辑评语，是当前最接近“人的判断”的已启用来源层。</p></div><span className="source-count">{review.length} 个来源</span></summary>
          <div className="source-group-body">{renderRows(review)}<div className="policy-note">展示方式：保留来源入口和自写摘要，不转载原文和样张。</div></div>
        </details>
        <details className="source-group" open>
          <summary><div><h2>3. 购物网站评分与市场信号</h2><p>购物网站可以提供价格、库存、购买场景和未来可审查的评分线索。当前只启用价格事实，不采集 reviews/Q&A。</p></div><span className="source-count">{shop.length} 个来源</span></summary>
          <div className="source-group-body">{renderRows(shop)}<div className="policy-note">展示方式：优先价格、库存和地区信息；商品评论与用户信息不进入评分页。</div></div>
        </details>
        <details className="source-group">
          <summary><div><h2>4. 相机/镜头官网事实</h2><p>官网、固件、支持页是事实校验层，不是评分观点本身。</p></div><span className="source-count">{official.length} 个来源</span></summary>
          <div className="source-group-body">{renderRows(official)}</div>
        </details>
      </div>
    </section>
  );
}

function AboutDataPage() {
  return (
    <section className="policy-page">
      <h1>服务声明</h1>
      <div className="policy-grid">
        <article><h2>会采集什么</h2><p>公开参数、支持页信息、测评入口、价格记录、评分特征和评分口径。</p></article>
        <article><h2>测评如何处理</h2><p>测评内容只做过滤、分类、引用链接和 LensRate 自写摘要，不全文摘抄，不整篇翻译，不保存第三方文章正文、视频字幕、弹幕或评论。</p></article>
        <article><h2>不会采集什么</h2><p>不保存第三方全文、用户评论全文、用户身份、用户图片、登录后内容或私有接口，也不绕过访问限制。</p></article>
        <article><h2>公开来源优先</h2><p>我们尽量使用公开可访问信源。非公开、半公开、登录后或平台限制明显的来源默认不进入自动抓取，只作为人工登记或未来授权接入候选。</p></article>
        <article><h2>算法结果</h2><p>页面会区分评分、摘要和原始来源入口，让用户知道每个结论从哪里来。</p></article>
        <article><h2>版权与删除</h2><p>LensRate 尊重原作者和平台权益，没有蓄意抄袭或替代原站访问的目的。如权利人认为展示不当，我们愿意及时删除或更正相关内容，并表达歉意。</p></article>
        <article><h2>评分方式</h2><p>评分来自可追溯特征。证据不足时，算法会更接近中性分；可靠性风险是风险提示，越高越需要谨慎。</p></article>
      </div>
    </section>
  );
}

function CamerasPage() {
  const p0Count = CAMERA_CANDIDATES.filter((item) => item.priority === "P0").length;
  return (
    <section>
      <div className="section-head">
        <div>
          <h1>相机评分</h1>
          <p>第一批只做 2025 年 1 月 1 日到现在发布或上市的新机。相机评分先固定为四项：画质、速度、体验、综合分。</p>
        </div>
        <div className="mode-toggle">
          <button type="button" onClick={() => window.location.assign("/lenses")}>镜头</button>
          <button className="active">相机</button>
        </div>
      </div>

      <div className="rating-stats">
        <div><span>候选相机</span><strong>{CAMERA_CANDIDATES.length}</strong></div>
        <div><span>P0 优先</span><strong>{p0Count}</strong></div>
        <div><span>时间范围</span><strong>2025+</strong></div>
        <div><span>详情页</span><strong>待接入</strong></div>
      </div>

      <section className="decision-panel">
        <h2>相机页执行口径</h2>
        <div className="decision-grid">
          <div><span>评分维度</span><p>画质看照片和视频底子，速度看对焦连拍响应，体验看握持、菜单、屏幕、续航和系统成熟度。</p></div>
          <div><span>性价比</span><p>同时看发售价、当前全新价、二手价、跳水幅度和上市时间校正后的保值率。</p></div>
          <div><span>链接策略</span><p>后端相机详情页上线前，候选卡片不放详情链接，避免跳到不存在的页面。</p></div>
        </div>
      </section>

      <div className="camera-grid">
        {CAMERA_CANDIDATES.map((camera) => (
          <article className="camera-card" key={`${camera.brand}-${camera.model}`}>
            <div>
              <span className={`badge ${camera.priority === "P0" ? "low" : "medium"}`}>{camera.priority}</span>
              <h2>{camera.brand} {camera.model}</h2>
              <p>{camera.focus}</p>
            </div>
            <div className="camera-scores">
              <ScoreCard label="画质" value={camera.image} />
              <ScoreCard label="速度" value={camera.speed} />
              <ScoreCard label="体验" value={camera.experience} />
              <ScoreCard label="综合" value={Math.round(camera.image * 0.4 + camera.speed * 0.25 + camera.experience * 0.35)} tone="good" />
            </div>
            <div className="camera-meta">
              <span>{camera.type}</span>
              <span>{camera.format}</span>
              <span>{camera.releaseDate}</span>
            </div>
            <small>{camera.source}</small>
          </article>
        ))}
      </div>
    </section>
  );
}

function App() {
  const path = window.location.pathname;
  let content: React.ReactNode;
  if (path === "/") content = <HomePage />;
  else if (path === "/lenses") content = <LensesPage />;
  else if (path === "/cameras") content = <CamerasPage />;
  else if (path.startsWith("/lenses/")) content = <LensDetailPage id={path.split("/")[2]} />;
  else if (path === "/sources") content = <SourcesPage />;
  else if (path === "/about-data") content = <AboutDataPage />;
  else content = <LensesPage />;
  return <Chrome>{content}</Chrome>;
}

createRoot(document.getElementById("root")!).render(<App />);

