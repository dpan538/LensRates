from django.contrib import admin

from .models import ExtractedFeature, LensScore, ScoreExplanation, UseCaseScore


@admin.register(ExtractedFeature)
class ExtractedFeatureAdmin(admin.ModelAdmin):
    list_display = ("lens", "feature_category", "feature_name", "feature_value_numeric", "feature_unit", "extraction_method", "confidence_score")
    list_filter = ("lens", "feature_category", "feature_name", "extraction_method", "is_derived")
    search_fields = ("lens__brand", "lens__model_name", "feature_name", "feature_value_text", "rationale")


@admin.register(LensScore)
class LensScoreAdmin(admin.ModelAdmin):
    list_display = ("lens", "scoring_version", "overall_score", "value_score", "reliability_risk_score", "data_confidence_score", "score_status", "computed_at")
    list_filter = ("scoring_version", "score_status")
    search_fields = ("lens__brand", "lens__model_name", "notes")


@admin.register(UseCaseScore)
class UseCaseScoreAdmin(admin.ModelAdmin):
    list_display = ("lens", "use_case_name", "score", "confidence_score", "scoring_version")
    list_filter = ("use_case_name", "scoring_version")
    search_fields = ("lens__brand", "lens__model_name", "rationale_summary")


@admin.register(ScoreExplanation)
class ScoreExplanationAdmin(admin.ModelAdmin):
    list_display = ("lens", "score_name", "lens_score", "created_at")
    list_filter = ("score_name",)
    search_fields = ("lens__brand", "lens__model_name", "explanation_text", "confidence_note")
