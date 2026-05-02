from django.core.management.base import BaseCommand
from django.utils import timezone

from ingestion.models import CrawlJob, CrawlLog
from ingestion.services.source_policy_gate import SourcePolicyGate
from sources.models import Source


class Command(BaseCommand):
    help = "Run a policy-gated, no-network audit pass over seed sources."

    def add_arguments(self, parser):
        parser.add_argument(
            "--requested-by",
            default="seed-audit",
            help="Actor label stored on CrawlJob rows.",
        )

    def handle(self, *args, **options):
        gate = SourcePolicyGate()
        requested_by = options["requested_by"]
        allowed = 0
        blocked = 0

        for source in Source.objects.order_by("source_type", "source_name"):
            job = CrawlJob.objects.create(
                source=source,
                job_type=CrawlJob.JobType.DISCOVER,
                scope_label=f"source audit: {source.source_name}",
                scope_json={
                    "source_type": source.source_type,
                    "base_url": source.base_url,
                    "no_network": True,
                    "purpose": "source-level intake readiness audit",
                },
                status=CrawlJob.Status.RUNNING,
                requested_by=requested_by,
                started_at=timezone.now(),
                config_json={
                    "operation": "audit_source",
                    "requested_fields": ["metadata", "link"],
                    "blocked_content": ["raw_html", "full_text", "user_content", "pii", "images"],
                },
            )
            decision = gate.check(
                source=source,
                operation="audit_source",
                requested_fields=["metadata", "link"],
                wants_raw_html=False,
                wants_full_text=False,
                wants_user_content=False,
                wants_pii=False,
                crawl_job=job,
                item_url=source.base_url,
            )
            job.finished_at = timezone.now()
            if decision.allowed:
                allowed += 1
                job.status = CrawlJob.Status.SUCCEEDED
                job.items_processed = 1
                CrawlLog.objects.create(
                    crawl_job=job,
                    source=source,
                    level=CrawlLog.Level.INFO,
                    message="Source audit allowed: metadata/link intake can proceed after source-specific robots/TOS review.",
                    item_url=source.base_url,
                    context_json={
                        "policy_id": decision.policy_id,
                        "collection_mode": decision.collection_mode,
                        "no_network": True,
                    },
                )
            else:
                blocked += 1
                job.status = CrawlJob.Status.BLOCKED
                job.items_skipped = max(job.items_skipped, 1)
            job.save()

        self.stdout.write(self.style.SUCCESS(f"Source audit complete: {allowed} allowed, {blocked} blocked."))
        self.stdout.write("No external network requests were made.")
