from pathlib import Path

import yaml
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.dateparse import parse_date

from catalog.models import Lens, LensAlias, normalize_lens_name
from ingestion.models import CrawlJob
from ingestion.services.source_policy_gate import SourcePolicyGate
from sources.models import Source, SourceItem


class Command(BaseCommand):
    help = "Import curated seed lenses and source items without external network access."

    def handle(self, *args, **options):
        path = Path(__file__).resolve().parents[3] / "data" / "seed_lenses.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        gate = SourcePolicyGate()
        lenses_count = aliases_count = items_count = skipped_count = 0

        for row in data["lenses"]:
            lens_fields = {key: row.get(key) for key in [
                "brand",
                "line_name",
                "model_name",
                "normalized_name",
                "mount",
                "sensor_format",
                "lens_type",
                "focal_length_label",
                "max_aperture_label",
                "status",
                "primary_official_url",
            ]}
            lens_fields["release_date"] = parse_date(row["release_date"]) if row.get("release_date") else None
            lens, _ = Lens.objects.update_or_create(
                normalized_name=row["normalized_name"],
                defaults=lens_fields,
            )
            lenses_count += 1

            for alias in row.get("aliases", []):
                _, created = LensAlias.objects.update_or_create(
                    lens=lens,
                    alias_normalized=normalize_lens_name(alias["text"]),
                    alias_type=alias.get("type", LensAlias.AliasType.OFFICIAL),
                    defaults={
                        "alias_text": alias["text"],
                        "locale": alias.get("locale", ""),
                        "is_searchable": alias.get("is_searchable", True),
                    },
                )
                aliases_count += int(created)

            for item in row.get("source_items", []):
                source = Source.objects.get(source_name=item["source_name"])
                job = CrawlJob.objects.create(source=source, job_type=CrawlJob.JobType.IMPORT_SEED, status=CrawlJob.Status.RUNNING, scope_label=lens.model_name)
                requested_fields = item.get("requested_fields")
                if requested_fields is None:
                    requested_fields = ["metadata", "link", "price"] if item["item_type"] == SourceItem.ItemType.PRICE_PAGE else ["metadata", "link", "summary"]
                decision = gate.check(
                    source=source,
                    operation="import_seed",
                    requested_fields=requested_fields,
                    wants_full_text=False,
                    wants_user_content=False,
                    wants_pii=False,
                    crawl_job=job,
                    item_url=item["canonical_url"],
                )
                if not decision.allowed:
                    skipped_count += 1
                    continue
                SourceItem.objects.update_or_create(
                    source=source,
                    lens=lens,
                    canonical_url=item["canonical_url"],
                    defaults={
                        "item_type": item["item_type"],
                        "title": item.get("title", f"{lens} source"),
                        "language": item.get("language", "en"),
                        "fetched_at": timezone.now(),
                        "metadata_json": {"seed": True, "notes": row.get("notes", ""), **item.get("metadata_json", {})},
                        "derived_summary": item.get("derived_summary", "Seed/manual source item; no external network access was performed."),
                        "citation_label": item.get("citation_label", source.source_name),
                        "source_status": SourceItem.SourceStatus.ACTIVE,
                    },
                )
                items_count += 1
                job.status = CrawlJob.Status.SUCCEEDED
                job.items_processed = 1
                job.finished_at = timezone.now()
                job.save(update_fields=["status", "items_processed", "finished_at", "updated_at"])

        self.stdout.write(self.style.SUCCESS(f"Imported seed lenses: {lenses_count}; aliases created: {aliases_count}; source items upserted: {items_count}; blocked/skipped: {skipped_count}."))
