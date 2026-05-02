from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ExtractedFeature(TimeStampedModel):
    class FeatureCategory(models.TextChoices):
        SPECIFICATION = "specification", "Specification"
        OPTICAL = "optical", "Optical"
        HANDLING = "handling", "Handling"
        PRICE = "price", "Price"
        RELIABILITY = "reliability", "Reliability"
        CONFIDENCE = "confidence", "Confidence"

    class ExtractionMethod(models.TextChoices):
        SEED = "seed", "Seed"
        MANUAL = "manual", "Manual"
        RULES = "rules", "Rules"
        MOCK_EXTRACTOR = "mock_extractor", "Mock extractor"
        LLM_SUMMARY = "llm_summary", "LLM summary"

    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, related_name="features")
    source_item = models.ForeignKey("sources.SourceItem", on_delete=models.PROTECT, related_name="features")
    feature_category = models.CharField(max_length=60, choices=FeatureCategory.choices, db_index=True)
    feature_name = models.CharField(max_length=140, db_index=True)
    feature_value_numeric = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    feature_value_text = models.TextField(blank=True)
    feature_value_json = models.JSONField(default=dict, blank=True)
    feature_unit = models.CharField(max_length=40, blank=True)
    extraction_method = models.CharField(max_length=60, choices=ExtractionMethod.choices, db_index=True)
    is_derived = models.BooleanField(default=False, db_index=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=4, default=0.7000)
    rationale = models.TextField(blank=True)

    class Meta:
        ordering = ["lens", "feature_category", "feature_name"]
        constraints = [
            models.UniqueConstraint(fields=["lens", "feature_name", "source_item"], name="unique_feature_source")
        ]

    def __str__(self):
        return f"{self.lens} {self.feature_name}"


class LensScore(TimeStampedModel):
    class ScoreStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, related_name="scores")
    scoring_version = models.CharField(max_length=40, db_index=True)
    overall_score = models.DecimalField(max_digits=5, decimal_places=2)
    optical_score = models.DecimalField(max_digits=5, decimal_places=2)
    autofocus_handling_score = models.DecimalField(max_digits=5, decimal_places=2)
    value_score = models.DecimalField(max_digits=5, decimal_places=2)
    user_reputation_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    use_case_fit_score = models.DecimalField(max_digits=5, decimal_places=2)
    reliability_risk_score = models.DecimalField(max_digits=5, decimal_places=2)
    data_confidence_score = models.DecimalField(max_digits=5, decimal_places=2)
    score_status = models.CharField(max_length=40, choices=ScoreStatus.choices, default=ScoreStatus.PUBLISHED, db_index=True)
    inputs_hash = models.CharField(max_length=128, blank=True, db_index=True)
    computed_at = models.DateTimeField(default=timezone.now, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["lens", "-computed_at"]
        indexes = [models.Index(fields=["scoring_version", "score_status"])]

    def __str__(self):
        return f"{self.lens} {self.scoring_version} {self.overall_score}"


class UseCaseScore(TimeStampedModel):
    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, related_name="use_case_scores")
    scoring_version = models.CharField(max_length=40, db_index=True)
    use_case_name = models.CharField(max_length=80, db_index=True)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2)
    rationale_summary = models.TextField(blank=True)
    computed_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["lens", "use_case_name"]
        constraints = [
            models.UniqueConstraint(fields=["lens", "scoring_version", "use_case_name"], name="unique_use_case_score")
        ]

    def __str__(self):
        return f"{self.lens} {self.use_case_name} {self.score}"


class ScoreExplanation(TimeStampedModel):
    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, related_name="score_explanations")
    lens_score = models.ForeignKey(LensScore, on_delete=models.CASCADE, null=True, blank=True, related_name="explanations")
    score_name = models.CharField(max_length=80, db_index=True)
    explanation_text = models.TextField()
    explanation_json = models.JSONField(default=dict, blank=True)
    supporting_feature_ids = models.JSONField(default=list, blank=True)
    supporting_source_item_ids = models.JSONField(default=list, blank=True)
    confidence_note = models.TextField(blank=True)

    class Meta:
        ordering = ["lens", "score_name"]

    def __str__(self):
        return f"{self.lens} {self.score_name}"
