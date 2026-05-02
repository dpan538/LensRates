from django.contrib import admin

from .models import Source, SourceItem, SourcePolicy


class SourcePolicyInline(admin.StackedInline):
    model = SourcePolicy
    extra = 0
    fields = (
        "policy_version",
        "policy_status",
        "collection_mode",
        "allowed_fields",
        "blocked_fields",
        "store_raw_html",
        "store_full_text",
        "store_user_content",
        "pii_allowed",
        "max_requests_per_hour",
        "min_interval_seconds",
        "reviewer",
        "review_notes",
        "effective_from",
        "effective_to",
    )


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("source_name", "source_type", "source_risk_level", "default_usage_mode", "active", "login_required")
    list_filter = ("source_type", "source_risk_level", "default_usage_mode", "active", "login_required")
    search_fields = ("source_name", "organization_name", "base_url")
    inlines = [SourcePolicyInline]


@admin.register(SourcePolicy)
class SourcePolicyAdmin(admin.ModelAdmin):
    list_display = (
        "source",
        "policy_version",
        "policy_status",
        "collection_mode",
        "store_full_text",
        "store_user_content",
        "pii_allowed",
        "effective_from",
        "effective_to",
    )
    list_filter = ("policy_status", "source__source_type", "collection_mode", "store_full_text", "store_user_content", "pii_allowed")
    search_fields = ("source__source_name", "reviewer", "review_notes")
    fieldsets = (
        ("Policy identity", {"fields": ("source", "policy_version", "policy_status", "collection_mode")}),
        ("Review evidence", {"fields": ("robots_checked_at", "robots_result", "tos_checked_at", "tos_result", "reviewer", "review_notes")}),
        ("Allowed data boundary", {"fields": ("allowed_fields", "blocked_fields", "store_raw_html", "store_full_text", "store_user_content", "pii_allowed")}),
        ("Rate and effective window", {"fields": ("max_requests_per_hour", "min_interval_seconds", "effective_from", "effective_to")}),
    )


@admin.register(SourceItem)
class SourceItemAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "lens", "item_type", "source_status", "fetched_at")
    list_filter = ("source", "item_type", "lens", "source_status")
    search_fields = ("title", "canonical_url", "citation_label", "lens__model_name")
