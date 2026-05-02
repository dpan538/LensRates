from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class CrawlJob(TimeStampedModel):
    class JobType(models.TextChoices):
        IMPORT_SEED = "import_seed", "Import seed"
        DISCOVER = "discover", "Discover"
        SYNC_SPECS = "sync_specs", "Sync specs"
        SYNC_SUPPORT = "sync_support", "Sync support"
        SYNC_PRICES = "sync_prices", "Sync prices"
        SUMMARIZE_REVIEWS = "summarize_reviews", "Summarize reviews"
        BUILD_FEATURES = "build_features", "Build features"
        RECOMPUTE_SCORES = "recompute_scores", "Recompute scores"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        BLOCKED = "blocked", "Blocked"

    source = models.ForeignKey("sources.Source", on_delete=models.SET_NULL, null=True, blank=True, related_name="crawl_jobs")
    job_type = models.CharField(max_length=60, choices=JobType.choices, db_index=True)
    scope_label = models.CharField(max_length=220, blank=True)
    scope_json = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=40, choices=Status.choices, default=Status.QUEUED, db_index=True)
    requested_by = models.CharField(max_length=120, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    items_discovered = models.PositiveIntegerField(default=0)
    items_processed = models.PositiveIntegerField(default=0)
    items_skipped = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)
    config_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.job_type} {self.status} {self.scope_label}"


class CrawlLog(models.Model):
    class Level(models.TextChoices):
        DEBUG = "debug", "Debug"
        INFO = "info", "Info"
        WARNING = "warning", "Warning"
        ERROR = "error", "Error"

    crawl_job = models.ForeignKey(CrawlJob, on_delete=models.CASCADE, null=True, blank=True, related_name="logs")
    source = models.ForeignKey("sources.Source", on_delete=models.SET_NULL, null=True, blank=True, related_name="crawl_logs")
    level = models.CharField(max_length=20, choices=Level.choices, db_index=True)
    event_at = models.DateTimeField(auto_now_add=True, db_index=True)
    message = models.TextField()
    item_url = models.URLField(max_length=1500, blank=True)
    http_status = models.IntegerField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    context_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-event_at"]

    def __str__(self):
        return f"{self.level} {self.message[:80]}"
