from django.contrib import admin

from .models import PriceSnapshot


@admin.register(PriceSnapshot)
class PriceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("lens", "retailer_name", "region", "currency", "price_amount", "condition", "stock_status", "captured_at")
    list_filter = ("retailer_name", "currency", "condition", "stock_status", "region")
    search_fields = ("lens__brand", "lens__model_name", "retailer_name", "product_url")
