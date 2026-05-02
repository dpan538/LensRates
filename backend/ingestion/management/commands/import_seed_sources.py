from pathlib import Path

import yaml
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_date

from sources.models import Source, SourcePolicy


class Command(BaseCommand):
    help = "Import source registry and default policies from backend/data/seed_sources.yaml."

    def handle(self, *args, **options):
        path = Path(__file__).resolve().parents[3] / "data" / "seed_sources.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        created_sources = 0
        updated_sources = 0
        policies = 0

        for row in data["sources"]:
            policy_data = row.pop("policy")
            source, created = Source.objects.update_or_create(
                source_name=row["source_name"],
                defaults=row,
            )
            created_sources += int(created)
            updated_sources += int(not created)
            SourcePolicy.objects.update_or_create(
                source=source,
                policy_version=policy_data.get("policy_version", "v1"),
                defaults={
                    **policy_data,
                    "effective_from": parse_date(policy_data["effective_from"]) if policy_data.get("effective_from") else None,
                    "effective_to": parse_date(policy_data["effective_to"]) if policy_data.get("effective_to") else None,
                },
            )
            policies += 1

        self.stdout.write(self.style.SUCCESS(f"Imported seed sources: {created_sources} created, {updated_sources} updated, {policies} policies upserted."))
