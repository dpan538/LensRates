import hashlib
import json
from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from catalog.models import Lens
from pricing.models import PriceSnapshot
from scoring.models import ExtractedFeature, LensScore, ScoreExplanation, UseCaseScore
from sources.models import SourceItem


SCORING_VERSION = "v0"


def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def shrink(raw_score: float, confidence: float, baseline: float = 60.0) -> float:
    confidence = clamp(confidence, 0.0, 1.0)
    return clamp(baseline * (1 - confidence) + raw_score * confidence)


@dataclass
class ScoreBundle:
    lens_score: LensScore
    use_case_scores: list[UseCaseScore]
    explanations: list[ScoreExplanation]


class ScoringV0:
    def recompute_lens(self, lens: Lens) -> ScoreBundle:
        features = list(lens.features.select_related("source_item", "source_item__source"))
        by_name = {f.feature_name: f for f in features}
        data_confidence = self._data_confidence(lens, features)

        optical_raw = self._feature_value(by_name, "optical_summary_score", 62)
        optical_conf = self._confidence_for(features, {"optical_summary_score", "close_focus_score"})
        optical_score = shrink(optical_raw, optical_conf)

        af_raw = self._feature_value(by_name, "af_handling_summary_score", 62)
        handling_inputs = {"af_handling_summary_score", "weather_sealed", "stabilization", "weight_g"}
        af_score = shrink(af_raw, self._confidence_for(features, handling_inputs))

        value_raw = self._feature_value(by_name, "value_signal_score", 60)
        value_conf = self._confidence_for(features, {"value_signal_score", "sample_price_snapshot"})
        if not PriceSnapshot.objects.filter(lens=lens).exists():
            value_conf *= 0.55
        value_score = shrink(value_raw, value_conf)

        reliability_raw = self._reliability_raw(by_name)
        reliability_conf = self._confidence_for(features, {"firmware_signal", "data_coverage_signal"})
        reliability_risk = shrink(reliability_raw, reliability_conf, baseline=35)

        use_cases = self._use_cases(lens, by_name, optical_score, af_score, value_score, data_confidence)
        use_case_fit_raw = sum(item["score"] for item in use_cases) / len(use_cases)
        use_case_fit_score = shrink(use_case_fit_raw, data_confidence / 100)

        overall_raw = (
            0.35 * optical_score
            + 0.25 * af_score
            + 0.20 * value_score
            + 0.15 * use_case_fit_score
            + 0.05 * (100 - reliability_risk)
        )
        overall_score = shrink(overall_raw, data_confidence / 100)
        inputs_hash = self._inputs_hash(features)

        with transaction.atomic():
            lens_score = LensScore.objects.create(
                lens=lens,
                scoring_version=SCORING_VERSION,
                overall_score=self._decimal(overall_score),
                optical_score=self._decimal(optical_score),
                autofocus_handling_score=self._decimal(af_score),
                value_score=self._decimal(value_score),
                user_reputation_score=None,
                use_case_fit_score=self._decimal(use_case_fit_score),
                reliability_risk_score=self._decimal(reliability_risk),
                data_confidence_score=self._decimal(data_confidence),
                score_status=LensScore.ScoreStatus.PUBLISHED,
                inputs_hash=inputs_hash,
                computed_at=timezone.now(),
                notes="当前评分使用已登记的公开来源与人工校验特征；不会伪造社区口碑数据。",
            )
            UseCaseScore.objects.filter(lens=lens, scoring_version=SCORING_VERSION).delete()
            use_case_models = [
                UseCaseScore.objects.create(
                    lens=lens,
                    scoring_version=SCORING_VERSION,
                    use_case_name=item["name"],
                    score=self._decimal(item["score"]),
                    confidence_score=self._decimal(item["confidence"] * 100),
                    rationale_summary=item["rationale"],
                )
                for item in use_cases
            ]
            ScoreExplanation.objects.filter(lens=lens, lens_score__scoring_version=SCORING_VERSION).delete()
            explanations = self._build_explanations(
                lens=lens,
                lens_score=lens_score,
                features=features,
                overall_raw=overall_raw,
                optical_conf=optical_conf,
                af_conf=self._confidence_for(features, handling_inputs),
                value_conf=value_conf,
                reliability_conf=reliability_conf,
            )
            explanation_models = [ScoreExplanation.objects.create(**payload) for payload in explanations]

        return ScoreBundle(lens_score, use_case_models, explanation_models)

    def _feature_value(self, by_name: dict[str, ExtractedFeature], name: str, default: float) -> float:
        feature = by_name.get(name)
        if feature and feature.feature_value_numeric is not None:
            return float(feature.feature_value_numeric)
        return default

    def _confidence_for(self, features: list[ExtractedFeature], names: set[str]) -> float:
        selected = [f for f in features if f.feature_name in names]
        if not selected:
            return 0.25
        coverage = min(len({f.feature_name for f in selected}) / max(len(names), 1), 1.0)
        avg_conf = sum(float(f.confidence_score) for f in selected) / len(selected)
        source_types = {f.source_item.source.source_type for f in selected}
        diversity = min(len(source_types) / 3, 1.0)
        return clamp(0.45 * coverage + 0.35 * avg_conf + 0.20 * diversity, 0, 1)

    def _data_confidence(self, lens: Lens, features: list[ExtractedFeature]) -> float:
        names = {f.feature_name for f in features}
        coverage_required = {
            "weight_g",
            "weather_sealed",
            "stabilization",
            "close_focus_score",
            "firmware_signal",
            "optical_summary_score",
            "af_handling_summary_score",
            "value_signal_score",
            "data_coverage_signal",
            "sample_review_summary",
            "sample_price_snapshot",
        }
        coverage = len(names & coverage_required) / len(coverage_required)
        source_types = {item.source.source_type for item in SourceItem.objects.filter(lens=lens).select_related("source")}
        diversity = min(len(source_types) / 4, 1.0)
        avg_conf = sum(float(f.confidence_score) for f in features) / len(features) if features else 0.0
        has_price = PriceSnapshot.objects.filter(lens=lens).exists()
        has_official = any("official" in source_type for source_type in source_types)
        has_review = "professional_reviews" in source_types
        has_support = any("support" in source_type for source_type in source_types)
        completeness = sum([has_price, has_official, has_review, has_support]) / 4
        return clamp(100 * (0.30 * coverage + 0.25 * diversity + 0.25 * avg_conf + 0.20 * completeness))

    def _reliability_raw(self, by_name: dict[str, ExtractedFeature]) -> float:
        firmware_signal = self._feature_value(by_name, "firmware_signal", 55)
        coverage_signal = self._feature_value(by_name, "data_coverage_signal", 60)
        risk = 45 - (firmware_signal - 50) * 0.35 - (coverage_signal - 50) * 0.15
        return clamp(risk)

    def _use_cases(self, lens: Lens, by_name: dict[str, ExtractedFeature], optical: float, af: float, value: float, data_confidence: float) -> list[dict]:
        weight = self._feature_value(by_name, "weight_g", 650)
        close_focus = self._feature_value(by_name, "close_focus_score", 60)
        is_zoom = lens.lens_type == Lens.LensType.ZOOM
        aperture_fast = "1." in lens.max_aperture_label or "2.8" in lens.max_aperture_label
        travel_weight_component = clamp(95 - max(weight - 350, 0) / 12)
        portrait = clamp(0.45 * optical + 0.25 * af + 0.20 * (82 if aperture_fast else 58) + 0.10 * close_focus)
        travel = clamp(0.30 * value + 0.25 * travel_weight_component + 0.25 * (82 if is_zoom else 65) + 0.20 * af)
        video = clamp(0.35 * af + 0.25 * self._feature_value(by_name, "stabilization", 55) + 0.20 * travel_weight_component + 0.20 * optical)
        landscape = clamp(0.55 * optical + 0.20 * travel_weight_component + 0.25 * (78 if is_zoom else 68))
        confidence = clamp(data_confidence / 100, 0.25, 0.95)
        return [
            {"name": "portrait", "score": shrink(portrait, confidence), "confidence": confidence, "rationale": "由画质摘要、对焦/操控、光圈等级和近摄能力推导。"},
            {"name": "travel", "score": shrink(travel, confidence), "confidence": confidence, "rationale": "由性价比、重量、变焦通用性和操控表现推导。"},
            {"name": "video", "score": shrink(video, confidence), "confidence": confidence, "rationale": "由对焦/操控、防抖、体积重量和画质表现推导。"},
            {"name": "landscape", "score": shrink(landscape, confidence), "confidence": confidence, "rationale": "由画质摘要、重量和焦段通用性推导。"},
        ]

    def _build_explanations(self, lens, lens_score, features, overall_raw, optical_conf, af_conf, value_conf, reliability_conf):
        feature_ids = [f.id for f in features]
        source_ids = sorted({f.source_item_id for f in features})
        common = {
            "lens": lens,
            "lens_score": lens_score,
            "supporting_feature_ids": feature_ids,
            "supporting_source_item_ids": source_ids,
        }
        return [
            {
                **common,
                "score_name": "overall",
                "explanation_text": "综合分由画质、对焦与操控、性价比、场景适配和可靠性风险组件加权得到。可靠性风险越低越有利；当信源可信度不足时，综合分会向 60 分收缩。",
                "explanation_json": {"overall_raw": round(overall_raw, 2), "weights": {"optical": 0.35, "autofocus_handling": 0.25, "value": 0.20, "use_case_fit": 0.15, "reliability_component": 0.05}},
                "confidence_note": f"信源可信度为 {lens_score.data_confidence_score}；当前结果来自已登记来源和人工校验记录。",
            },
            {
                **common,
                "score_name": "optical",
                "explanation_text": "画质分基于画质摘要和近摄能力信号，并根据来源充分程度做保守调整。",
                "explanation_json": {"confidence": round(optical_conf, 3)},
                "confidence_note": "专业测评信息只以摘要呈现，不转载第三方全文。",
            },
            {
                **common,
                "score_name": "autofocus_handling",
                "explanation_text": "对焦与操控分综合对焦摘要、密封、防抖和重量信号。",
                "explanation_json": {"confidence": round(af_conf, 3)},
                "confidence_note": "官网描述和测评摘要不会等同于实验室实测数据。",
            },
            {
                **common,
                "score_name": "value",
                "explanation_text": "性价比分使用价格定位和人民币参考价；当价格覆盖不足时会保持保守。",
                "explanation_json": {"confidence": round(value_conf, 3)},
                "confidence_note": "价格会优先采用国内人民币来源，海外价格只作补充。",
            },
            {
                **common,
                "score_name": "use_case_fit",
                "explanation_text": "场景适配分从规格、画质、操控、重量和价格推导人像、旅行、视频和风光适配度。",
                "explanation_json": {"use_cases": ["portrait", "travel", "video", "landscape"]},
                "confidence_note": "场景适配用于快速比较不同用途，不替代个人试用。",
            },
            {
                **common,
                "score_name": "reliability_risk",
                "explanation_text": "可靠性风险是风险值：越高越需要谨慎。综合分使用 100 减去该风险值作为可靠性组件。",
                "explanation_json": {"direction": "higher_risk_is_worse", "confidence": round(reliability_conf, 3)},
                "confidence_note": "风险当前只使用官方支持/固件信号，不使用未经核实的社区传闻。",
            },
            {
                **common,
                "score_name": "data_confidence",
                "explanation_text": "信源可信度考虑特征覆盖、来源多样性、平均抽取置信度、价格可用性、官网来源、支持来源和测评摘要。",
                "explanation_json": {"score": float(lens_score.data_confidence_score)},
                "confidence_note": "后续会用更多公开来源持续更新。",
            },
        ]

    def _inputs_hash(self, features: list[ExtractedFeature]) -> str:
        payload = [
            [f.id, f.feature_name, str(f.feature_value_numeric), f.feature_value_text, f.source_item_id, str(f.confidence_score)]
            for f in sorted(features, key=lambda item: item.id)
        ]
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()

    def _decimal(self, value: float) -> Decimal:
        return Decimal(str(round(value, 2)))
