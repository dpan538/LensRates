from pathlib import Path

import yaml
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Lens, LensSpec
from ingestion.models import CrawlJob
from ingestion.services.source_policy_gate import SourcePolicyGate
from pricing.models import PriceSnapshot
from scoring.models import ExtractedFeature
from sources.models import Source, SourceItem


class Command(BaseCommand):
    help = "Build LensSpec, PriceSnapshot, and ExtractedFeature rows from seed/manual YAML only."

    def handle(self, *args, **options):
        path = Path(__file__).resolve().parents[3] / "data" / "seed_features.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        gate = SourcePolicyGate()
        specs_count = prices_count = features_count = skipped_count = 0

        for row in data["lenses"]:
            lens = Lens.objects.get(normalized_name=row["normalized_name"])
            official_item = lens.source_items.filter(item_type=SourceItem.ItemType.PRODUCT_PAGE).first()
            support_item = lens.source_items.filter(item_type__in=[SourceItem.ItemType.SUPPORT_PAGE, SourceItem.ItemType.FIRMWARE_NOTICE]).first() or official_item
            review_item = lens.source_items.filter(item_type=SourceItem.ItemType.REVIEW).first() or official_item
            price_item = lens.source_items.filter(item_type=SourceItem.ItemType.PRICE_PAGE).first() or official_item

            source_for_job = official_item.source if official_item else Source.objects.first()
            job = CrawlJob.objects.create(source=source_for_job, job_type=CrawlJob.JobType.BUILD_FEATURES, status=CrawlJob.Status.RUNNING, scope_label=lens.model_name)
            decision = gate.check(
                source=source_for_job,
                operation="build_features",
                requested_fields=["metadata", "facts", "summary", "price"],
                crawl_job=job,
            )
            if not decision.allowed:
                skipped_count += 1
                continue

            for spec in row.get("specs", []):
                LensSpec.objects.update_or_create(
                    lens=lens,
                    spec_key=spec["spec_key"],
                    source_item=official_item,
                    defaults={
                        "spec_group": spec["spec_group"],
                        "value_text": str(spec.get("value_text", "")),
                        "value_numeric": spec.get("value_numeric"),
                        "value_unit": spec.get("value_unit", ""),
                        "value_json": spec.get("value_json", {}),
                        "confidence_score": spec.get("confidence_score", 0.8),
                        "observed_at": timezone.now(),
                    },
                )
                specs_count += 1

            price = row.get("sample_price_snapshot")
            if price:
                price_source_item = price_item
                PriceSnapshot.objects.update_or_create(
                    lens=lens,
                    source=price_source_item.source,
                    source_item=price_source_item,
                    retailer_name=price["retailer_name"],
                    product_url=price_source_item.canonical_url,
                    defaults={
                        "region": price.get("region", "US"),
                        "currency": price["currency"],
                        "price_amount": price["price_amount"],
                        "list_price_amount": price.get("list_price_amount"),
                        "stock_status": price.get("stock_status", PriceSnapshot.StockStatus.UNKNOWN),
                        "condition": price.get("condition", PriceSnapshot.Condition.NEW),
                        "shipping_included": price.get("shipping_included"),
                        "captured_at": timezone.now(),
                        "notes": "Seed/manual price snapshot for pipeline demonstration; not fetched from retailer.",
                    },
                )
                prices_count += 1

            for feature in row.get("features", []):
                source_item = {
                    "specification": official_item,
                    "reliability": support_item,
                    "optical": review_item,
                    "handling": review_item,
                    "price": price_item,
                    "confidence": official_item,
                }.get(feature["feature_category"], official_item)
                ExtractedFeature.objects.update_or_create(
                    lens=lens,
                    feature_name=feature["feature_name"],
                    source_item=source_item,
                    defaults={
                        "feature_category": feature["feature_category"],
                        "feature_value_numeric": feature.get("feature_value_numeric"),
                        "feature_value_text": feature.get("feature_value_text", ""),
                        "feature_value_json": feature.get("feature_value_json", {}),
                        "feature_unit": feature.get("feature_unit", ""),
                        "extraction_method": feature.get("extraction_method", ExtractedFeature.ExtractionMethod.SEED),
                        "is_derived": feature.get("is_derived", False),
                        "confidence_score": feature.get("confidence_score", 0.7),
                        "rationale": feature.get("rationale", "Seed/manual feature; no external network access was performed."),
                    },
                )
                features_count += 1
            job.status = CrawlJob.Status.SUCCEEDED
            job.items_processed = len(row.get("features", []))
            job.finished_at = timezone.now()
            job.save(update_fields=["status", "items_processed", "finished_at", "updated_at"])

        self.stdout.write(self.style.SUCCESS(f"Built seed data: {specs_count} specs, {prices_count} prices, {features_count} features; blocked/skipped jobs: {skipped_count}."))
