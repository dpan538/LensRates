from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PriceSnapshot(TimeStampedModel):
    class StockStatus(models.TextChoices):
        IN_STOCK = "in_stock", "In stock"
        BACKORDER = "backorder", "Backorder"
        OUT_OF_STOCK = "out_of_stock", "Out of stock"
        DISCONTINUED = "discontinued", "Discontinued"
        UNKNOWN = "unknown", "Unknown"

    class Condition(models.TextChoices):
        NEW = "new", "New"
        USED = "used", "Used"
        REFURBISHED = "refurbished", "Refurbished"

    lens = models.ForeignKey("catalog.Lens", on_delete=models.CASCADE, related_name="price_snapshots")
    source = models.ForeignKey("sources.Source", on_delete=models.PROTECT, related_name="price_snapshots")
    source_item = models.ForeignKey("sources.SourceItem", on_delete=models.SET_NULL, null=True, blank=True, related_name="price_snapshots")
    retailer_name = models.CharField(max_length=160, db_index=True)
    region = models.CharField(max_length=40, blank=True, db_index=True)
    currency = models.CharField(max_length=3, db_index=True)
    price_amount = models.DecimalField(max_digits=12, decimal_places=2)
    list_price_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    stock_status = models.CharField(max_length=40, choices=StockStatus.choices, default=StockStatus.UNKNOWN, db_index=True)
    condition = models.CharField(max_length=40, choices=Condition.choices, default=Condition.NEW, db_index=True)
    shipping_included = models.BooleanField(null=True, blank=True)
    captured_at = models.DateTimeField(default=timezone.now, db_index=True)
    product_url = models.URLField(max_length=1500)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["lens", "-captured_at"]
        indexes = [models.Index(fields=["lens", "-captured_at"])]

    def __str__(self):
        return f"{self.lens} {self.retailer_name} {self.currency} {self.price_amount}"
