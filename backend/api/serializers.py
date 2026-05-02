from rest_framework import serializers

from catalog.models import Lens, LensAlias, LensSpec
from pricing.models import PriceSnapshot
from scoring.models import ExtractedFeature, LensScore, ScoreExplanation, UseCaseScore
from sources.models import Source, SourceItem, SourcePolicy


class LensAliasSerializer(serializers.ModelSerializer):
    class Meta:
        model = LensAlias
        fields = ["alias_text", "alias_normalized", "alias_type", "locale", "is_searchable"]


class LensSpecSerializer(serializers.ModelSerializer):
    source_item_id = serializers.IntegerField()

    class Meta:
        model = LensSpec
        fields = ["id", "spec_group", "spec_key", "value_text", "value_numeric", "value_unit", "value_json", "source_item_id", "confidence_score", "observed_at"]


class SourcePolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SourcePolicy
        fields = ["id", "policy_version", "policy_status", "collection_mode", "allowed_fields", "blocked_fields", "store_raw_html", "store_full_text", "store_user_content", "pii_allowed", "max_requests_per_hour", "min_interval_seconds", "review_notes"]


class SourceSerializer(serializers.ModelSerializer):
    latest_policy = serializers.SerializerMethodField()

    class Meta:
        model = Source
        fields = ["id", "source_name", "source_type", "organization_name", "base_url", "language", "region", "login_required", "source_risk_level", "default_usage_mode", "active", "notes", "latest_policy"]

    def get_latest_policy(self, obj):
        policy = obj.policies.order_by("-created_at").first()
        return SourcePolicySerializer(policy).data if policy else None


class SourceItemSerializer(serializers.ModelSerializer):
    source = SourceSerializer()

    class Meta:
        model = SourceItem
        fields = ["id", "source", "item_type", "canonical_url", "title", "author_name", "published_at", "fetched_at", "language", "metadata_json", "derived_summary", "citation_label", "source_status"]


class PriceSnapshotSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source="source.source_name")

    class Meta:
        model = PriceSnapshot
        fields = ["id", "source_name", "retailer_name", "region", "currency", "price_amount", "list_price_amount", "stock_status", "condition", "shipping_included", "captured_at", "product_url", "notes"]


class ExtractedFeatureSerializer(serializers.ModelSerializer):
    source_item_id = serializers.IntegerField()
    source_label = serializers.CharField(source="source_item.citation_label", read_only=True)

    class Meta:
        model = ExtractedFeature
        fields = ["id", "source_item_id", "source_label", "feature_category", "feature_name", "feature_value_numeric", "feature_value_text", "feature_value_json", "feature_unit", "extraction_method", "is_derived", "confidence_score", "rationale"]


class LensScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = LensScore
        fields = ["id", "scoring_version", "overall_score", "optical_score", "autofocus_handling_score", "value_score", "user_reputation_score", "use_case_fit_score", "reliability_risk_score", "data_confidence_score", "score_status", "inputs_hash", "computed_at", "notes"]


class UseCaseScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = UseCaseScore
        fields = ["id", "scoring_version", "use_case_name", "score", "confidence_score", "rationale_summary", "computed_at"]


class ScoreExplanationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreExplanation
        fields = ["id", "lens_score_id", "score_name", "explanation_text", "explanation_json", "supporting_feature_ids", "supporting_source_item_ids", "confidence_note"]


class LensListSerializer(serializers.ModelSerializer):
    latest_score = serializers.SerializerMethodField()

    class Meta:
        model = Lens
        fields = ["id", "brand", "line_name", "model_name", "normalized_name", "mount", "sensor_format", "lens_type", "focal_length_label", "max_aperture_label", "release_date", "status", "official_msrp_amount", "official_msrp_currency", "primary_official_url", "latest_score"]

    def get_latest_score(self, obj):
        score = getattr(obj, "latest_score_obj", None) or obj.scores.order_by("-computed_at").first()
        return LensScoreSerializer(score).data if score else None


class LensDetailSerializer(LensListSerializer):
    aliases = LensAliasSerializer(many=True)
    specs = serializers.SerializerMethodField()
    price_snapshots = PriceSnapshotSerializer(many=True)
    sources = serializers.SerializerMethodField()
    features = serializers.SerializerMethodField()
    scores = serializers.SerializerMethodField()
    use_case_scores = serializers.SerializerMethodField()
    score_explanations = serializers.SerializerMethodField()

    class Meta(LensListSerializer.Meta):
        fields = LensListSerializer.Meta.fields + ["aliases", "specs", "price_snapshots", "sources", "features", "scores", "use_case_scores", "score_explanations"]

    def get_specs(self, obj):
        return self._group(LensSpecSerializer(obj.specs.all(), many=True).data, "spec_group")

    def get_sources(self, obj):
        return SourceItemSerializer(obj.source_items.select_related("source").all(), many=True).data

    def get_features(self, obj):
        return self._group(ExtractedFeatureSerializer(obj.features.select_related("source_item").all(), many=True).data, "feature_category")

    def get_scores(self, obj):
        return LensScoreSerializer(obj.scores.order_by("-computed_at")[:3], many=True).data

    def get_use_case_scores(self, obj):
        return UseCaseScoreSerializer(obj.use_case_scores.order_by("use_case_name"), many=True).data

    def get_score_explanations(self, obj):
        latest = obj.scores.order_by("-computed_at").first()
        qs = obj.score_explanations.filter(lens_score=latest) if latest else obj.score_explanations.none()
        return ScoreExplanationSerializer(qs, many=True).data

    def _group(self, rows, key):
        grouped = {}
        for row in rows:
            grouped.setdefault(row[key], []).append(row)
        return grouped
