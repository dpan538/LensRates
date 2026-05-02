from django.contrib import admin

from .models import Lens, LensAlias, LensSpec


class LensAliasInline(admin.TabularInline):
    model = LensAlias
    extra = 0


class LensSpecInline(admin.TabularInline):
    model = LensSpec
    extra = 0
    fields = ("spec_group", "spec_key", "value_text", "value_numeric", "value_unit", "source_item", "confidence_score")


@admin.register(Lens)
class LensAdmin(admin.ModelAdmin):
    list_display = ("brand", "model_name", "mount", "sensor_format", "lens_type", "status")
    list_filter = ("brand", "mount", "sensor_format", "lens_type", "status")
    search_fields = ("brand", "model_name", "normalized_name", "aliases__alias_text")
    inlines = [LensAliasInline, LensSpecInline]


@admin.register(LensAlias)
class LensAliasAdmin(admin.ModelAdmin):
    list_display = ("alias_text", "lens", "alias_type", "locale", "is_searchable")
    list_filter = ("alias_type", "locale", "is_searchable")
    search_fields = ("alias_text", "alias_normalized", "lens__model_name")


@admin.register(LensSpec)
class LensSpecAdmin(admin.ModelAdmin):
    list_display = ("lens", "spec_group", "spec_key", "value_text", "value_numeric", "value_unit", "confidence_score")
    list_filter = ("spec_group", "spec_key")
    search_fields = ("lens__brand", "lens__model_name", "spec_key", "value_text")
