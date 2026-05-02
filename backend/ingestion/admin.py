from django.contrib import admin

from .models import CrawlJob, CrawlLog


class CrawlLogInline(admin.TabularInline):
    model = CrawlLog
    extra = 0
    readonly_fields = ("event_at",)


@admin.register(CrawlJob)
class CrawlJobAdmin(admin.ModelAdmin):
    list_display = ("job_type", "source", "status", "scope_label", "items_processed", "items_skipped", "error_count", "created_at")
    list_filter = ("job_type", "status", "source")
    search_fields = ("scope_label", "requested_by")
    inlines = [CrawlLogInline]


@admin.register(CrawlLog)
class CrawlLogAdmin(admin.ModelAdmin):
    list_display = ("level", "source", "event_at", "message", "http_status", "duration_ms")
    list_filter = ("level", "source", "event_at")
    search_fields = ("message", "item_url")
