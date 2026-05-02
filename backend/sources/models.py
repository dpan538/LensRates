from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Source(TimeStampedModel):
    class SourceType(models.TextChoices):
        OFFICIAL_BRAND_SPECS = "official_brand_specs", "Official brand specs"
        OFFICIAL_SUPPORT_FIRMWARE = "official_support_firmware", "Official support/firmware"
        OFFICIAL_SUPPORT_COMPATIBILITY = "official_support_compatibility", "Official compatibility"
        OFFICIAL_SUPPORT_NOTICE = "official_support_notice", "Official support notice"
        PROFESSIONAL_REVIEWS = "professional_reviews", "Professional reviews"
        RETAILER_PRICE = "retailer_price", "Retailer price"
        PRICE_AGGREGATOR = "price_aggregator", "Price aggregator"
        PUBLIC_LENS_DATABASE = "public_lens_database", "Public lens database"
        COMMUNITY_UGC = "community_ugc", "Community UGC"
        COMMUNITY_FORUM = "community_forum", "Community forum"

    class RiskLevel(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class UsageMode(models.TextChoices):
        COLLECT_FACTS = "collect_facts", "Collect facts"
        COLLECT_METADATA_ONLY = "collect_metadata_only", "Collect metadata only"
        SUMMARIZE_ONLY = "summarize_only", "Summarize only"
        LINK_ONLY = "link_only", "Link only"
        AVOID = "avoid", "Avoid"

    source_name = models.CharField(max_length=220, unique=True, db_index=True)
    source_type = models.CharField(max_length=80, choices=SourceType.choices, db_index=True)
    organization_name = models.CharField(max_length=160, blank=True)
    base_url = models.URLField(max_length=1000)
    language = models.CharField(max_length=20, blank=True)
    region = models.CharField(max_length=40, blank=True)
    login_required = models.BooleanField(default=False, db_index=True)
    source_risk_level = models.CharField(max_length=20, choices=RiskLevel.choices, default=RiskLevel.MEDIUM, db_index=True)
    default_usage_mode = models.CharField(max_length=40, choices=UsageMode.choices, default=UsageMode.LINK_ONLY)
    active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["source_name"]

    def __str__(self):
        return self.source_name


class SourcePolicy(TimeStampedModel):
    class PolicyStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        APPROVED = "approved", "Approved"
        SUSPENDED = "suspended", "Suspended"
        REJECTED = "rejected", "Rejected"

    class CollectionMode(models.TextChoices):
        COLLECT_FACTS = "collect_facts", "Collect facts"
        COLLECT_METADATA_ONLY = "collect_metadata_only", "Collect metadata only"
        SUMMARIZE_ONLY = "summarize_only", "Summarize only"
        LINK_ONLY = "link_only", "Link only"
        AVOID = "avoid", "Avoid"

    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="policies")
    policy_version = models.CharField(max_length=40, default="v1")
    policy_status = models.CharField(max_length=20, choices=PolicyStatus.choices, default=PolicyStatus.DRAFT, db_index=True)
    collection_mode = models.CharField(max_length=40, choices=CollectionMode.choices, default=CollectionMode.LINK_ONLY, db_index=True)
    robots_checked_at = models.DateTimeField(null=True, blank=True)
    robots_result = models.TextField(blank=True)
    tos_checked_at = models.DateTimeField(null=True, blank=True)
    tos_result = models.TextField(blank=True)
    allowed_fields = models.JSONField(default=list, blank=True)
    blocked_fields = models.JSONField(default=list, blank=True)
    store_raw_html = models.BooleanField(default=False)
    store_full_text = models.BooleanField(default=False)
    store_user_content = models.BooleanField(default=False)
    pii_allowed = models.BooleanField(default=False)
    max_requests_per_hour = models.PositiveIntegerField(null=True, blank=True)
    min_interval_seconds = models.PositiveIntegerField(null=True, blank=True)
    reviewer = models.CharField(max_length=120, blank=True)
    review_notes = models.TextField(blank=True)
    effective_from = models.DateField(null=True, blank=True, db_index=True)
    effective_to = models.DateField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["source", "-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["source", "policy_version"], name="unique_source_policy_version")
        ]

    def __str__(self):
        return f"{self.source} {self.policy_version} {self.policy_status}"


class SourceItem(TimeStampedModel):
    class ItemType(models.TextChoices):
        PRODUCT_PAGE = "product_page", "Product page"
        FIRMWARE_NOTICE = "firmware_notice", "Firmware notice"
        SUPPORT_PAGE = "support_page", "Support page"
        REVIEW = "review", "Review"
        PRICE_PAGE = "price_page", "Price page"
        DATABASE_ENTRY = "database_entry", "Database entry"

    class SourceStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        CHANGED = "changed", "Changed"
        REMOVED = "removed", "Removed"

    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="items")
    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, null=True, blank=True, related_name="source_items")
    item_type = models.CharField(max_length=60, choices=ItemType.choices, db_index=True)
    canonical_url = models.URLField(max_length=1500, db_index=True)
    external_id = models.CharField(max_length=180, blank=True)
    title = models.CharField(max_length=300, blank=True)
    author_name = models.CharField(max_length=160, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    fetched_at = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=20, blank=True)
    content_hash = models.CharField(max_length=128, blank=True, db_index=True)
    metadata_json = models.JSONField(default=dict, blank=True)
    derived_summary = models.TextField(blank=True)
    citation_label = models.CharField(max_length=220, blank=True)
    source_status = models.CharField(max_length=40, choices=SourceStatus.choices, default=SourceStatus.ACTIVE, db_index=True)

    class Meta:
        ordering = ["source", "title"]
        constraints = [
            models.UniqueConstraint(fields=["source", "lens", "canonical_url"], name="unique_source_lens_item_url")
        ]

    def __str__(self):
        return self.title or self.canonical_url
