import re

from django.db import models
from django.utils import timezone


def normalize_lens_name(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()
    return re.sub(r"\s+", " ", cleaned)


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Lens(TimeStampedModel):
    class SensorFormat(models.TextChoices):
        FULL_FRAME = "full_frame", "Full-frame"
        APS_C = "aps_c", "APS-C"
        MEDIUM_FORMAT = "medium_format", "Medium format"
        MFT = "mft", "Micro Four Thirds"

    class LensType(models.TextChoices):
        PRIME = "prime", "Prime"
        ZOOM = "zoom", "Zoom"
        MACRO = "macro", "Macro"
        TELECONVERTER = "teleconverter", "Teleconverter"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        DISCONTINUED = "discontinued", "Discontinued"
        ANNOUNCED = "announced", "Announced"

    brand = models.CharField(max_length=80, db_index=True)
    line_name = models.CharField(max_length=120, blank=True)
    model_name = models.CharField(max_length=220, db_index=True)
    normalized_name = models.CharField(max_length=260, unique=True, db_index=True)
    mount = models.CharField(max_length=80, db_index=True)
    sensor_format = models.CharField(max_length=40, choices=SensorFormat.choices, db_index=True)
    lens_type = models.CharField(max_length=40, choices=LensType.choices, db_index=True)
    focal_length_label = models.CharField(max_length=80)
    max_aperture_label = models.CharField(max_length=80)
    release_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=40, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    official_msrp_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    official_msrp_currency = models.CharField(max_length=3, blank=True)
    primary_official_url = models.URLField(max_length=1000, blank=True)

    class Meta:
        ordering = ["brand", "model_name"]
        indexes = [
            models.Index(fields=["brand", "mount"]),
            models.Index(fields=["sensor_format", "lens_type"]),
        ]

    def save(self, *args, **kwargs):
        if not self.normalized_name:
            self.normalized_name = normalize_lens_name(f"{self.brand} {self.model_name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand} {self.model_name}"


class LensAlias(TimeStampedModel):
    class AliasType(models.TextChoices):
        OFFICIAL = "official", "Official"
        REGIONAL = "regional", "Regional"
        CHINESE = "chinese", "Chinese"
        SHORT = "short", "Short"
        SKU = "sku", "SKU"

    lens = models.ForeignKey(Lens, on_delete=models.CASCADE, related_name="aliases")
    alias_text = models.CharField(max_length=260)
    alias_normalized = models.CharField(max_length=260, db_index=True)
    alias_type = models.CharField(max_length=40, choices=AliasType.choices, default=AliasType.OFFICIAL)
    locale = models.CharField(max_length=20, blank=True)
    source = models.ForeignKey("sources.Source", on_delete=models.SET_NULL, null=True, blank=True, related_name="lens_aliases")
    is_searchable = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["lens", "alias_text"]
        constraints = [
            models.UniqueConstraint(fields=["lens", "alias_normalized", "alias_type"], name="unique_lens_alias")
        ]

    def save(self, *args, **kwargs):
        if not self.alias_normalized:
            self.alias_normalized = normalize_lens_name(self.alias_text)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.alias_text} -> {self.lens}"


class LensSpec(TimeStampedModel):
    class SpecGroup(models.TextChoices):
        OPTICAL = "optical", "Optical"
        AUTOFOCUS = "autofocus", "Autofocus"
        PHYSICAL = "physical", "Physical"
        COMPATIBILITY = "compatibility", "Compatibility"
        SUPPORT = "support", "Support"
        PRICING = "pricing", "Pricing"

    lens = models.ForeignKey(Lens, on_delete=models.CASCADE, related_name="specs")
    spec_group = models.CharField(max_length=60, choices=SpecGroup.choices, db_index=True)
    spec_key = models.CharField(max_length=120, db_index=True)
    value_text = models.TextField(blank=True)
    value_numeric = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    value_unit = models.CharField(max_length=40, blank=True)
    value_json = models.JSONField(default=dict, blank=True)
    source_item = models.ForeignKey("sources.SourceItem", on_delete=models.PROTECT, related_name="lens_specs")
    confidence_score = models.DecimalField(max_digits=5, decimal_places=4, default=0.7500)
    observed_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["lens", "spec_group", "spec_key"]
        constraints = [
            models.UniqueConstraint(fields=["lens", "spec_key", "source_item"], name="unique_lens_spec_source")
        ]

    def __str__(self):
        return f"{self.lens} {self.spec_key}"
