import json
from collections import Counter, defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Lens
from ingestion.models import CrawlJob, CrawlLog
from ingestion.services.source_policy_gate import SourcePolicyGate
from sources.models import Source, SourceItem


class Command(BaseCommand):
    help = "Build a no-network, policy-gated experimental collection plan for all known seed lenses and sources."

    def add_arguments(self, parser):
        parser.add_argument("--requested-by", default="experimental-collection-plan")
        parser.add_argument("--json-path", default="data/experimental_collection_plan.json")
        parser.add_argument("--md-path", default="docs/research/experimental_collection_round2.md")

    def handle(self, *args, **options):
        base_dir = Path(__file__).resolve().parents[3]
        project_dir = base_dir.parent
        json_path = (base_dir / options["json_path"]).resolve()
        md_path = (project_dir / options["md_path"]).resolve()
        requested_by = options["requested_by"]
        gate = SourcePolicyGate()

        source_rows = []
        lens_rows = []
        source_type_counts = Counter()
        decision_counts = Counter()
        block_reasons = Counter()

        for source in Source.objects.order_by("source_type", "source_name"):
            operation, fields, wants_user_content = self._operation_for_source(source)
            decision = gate.check(
                source=source,
                operation=operation,
                requested_fields=fields,
                wants_raw_html=False,
                wants_full_text=False,
                wants_user_content=wants_user_content,
                wants_pii=False,
            )
            source_type_counts[source.source_type] += 1
            decision_counts["allowed" if decision.allowed else "blocked"] += 1
            if not decision.allowed:
                block_reasons[decision.reason] += 1
            source_rows.append(
                {
                    "source_name": source.source_name,
                    "source_type": source.source_type,
                    "region": source.region,
                    "language": source.language,
                    "operation": operation,
                    "requested_fields": fields,
                    "allowed": decision.allowed,
                    "reason": decision.reason,
                    "collection_mode": decision.collection_mode,
                    "policy_id": decision.policy_id,
                    "network_accessed": False,
                }
            )

        for lens in Lens.objects.order_by("brand", "model_name").prefetch_related("source_items__source"):
            items = list(lens.source_items.select_related("source").order_by("item_type", "source__source_name"))
            allowed_items = 0
            blocked_items = 0
            item_rows = []
            for item in items:
                operation, fields, wants_user_content = self._operation_for_source(item.source)
                job = CrawlJob.objects.create(
                    source=item.source,
                    job_type=self._job_type_for_operation(operation),
                    scope_label=f"{lens.model_name} / {item.source.source_name}",
                    scope_json={
                        "lens_id": lens.id,
                        "source_item_id": item.id,
                        "canonical_url": item.canonical_url,
                        "no_network": True,
                        "purpose": "experimental collection readiness plan",
                    },
                    status=CrawlJob.Status.RUNNING,
                    requested_by=requested_by,
                    started_at=timezone.now(),
                    config_json={
                        "operation": operation,
                        "requested_fields": fields,
                        "blocked_content": ["raw_html", "full_text", "user_content", "pii", "images"],
                    },
                )
                decision = gate.check(
                    source=item.source,
                    operation=operation,
                    requested_fields=fields,
                    wants_raw_html=False,
                    wants_full_text=False,
                    wants_user_content=wants_user_content,
                    wants_pii=False,
                    crawl_job=job,
                    item_url=item.canonical_url,
                )
                job.finished_at = timezone.now()
                if decision.allowed:
                    allowed_items += 1
                    job.status = CrawlJob.Status.SUCCEEDED
                    job.items_processed = 1
                    CrawlLog.objects.create(
                        crawl_job=job,
                        source=item.source,
                        level=CrawlLog.Level.INFO,
                        message="Experimental collection plan allowed this source item for future extractor work. No network request was made.",
                        item_url=item.canonical_url,
                        context_json={
                            "policy_id": decision.policy_id,
                            "collection_mode": decision.collection_mode,
                            "operation": operation,
                            "no_network": True,
                        },
                    )
                else:
                    blocked_items += 1
                    job.status = CrawlJob.Status.BLOCKED
                job.save()
                item_rows.append(
                    {
                        "source_name": item.source.source_name,
                        "source_type": item.source.source_type,
                        "item_type": item.item_type,
                        "canonical_url": item.canonical_url,
                        "operation": operation,
                        "allowed": decision.allowed,
                        "reason": decision.reason,
                        "collection_mode": decision.collection_mode,
                    }
                )
            lens_rows.append(
                {
                    "lens_id": lens.id,
                    "brand": lens.brand,
                    "model_name": lens.model_name,
                    "known_source_items": len(items),
                    "allowed_items": allowed_items,
                    "blocked_items": blocked_items,
                    "items": item_rows,
                }
            )

        report = {
            "generated_at": timezone.now().isoformat(),
            "network_accessed": False,
            "known_sources": len(source_rows),
            "known_lenses": len(lens_rows),
            "source_type_counts": dict(source_type_counts),
            "decision_counts": dict(decision_counts),
            "block_reasons": dict(block_reasons),
            "sources": source_rows,
            "lenses": lens_rows,
        }
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(self._markdown(report), encoding="utf-8")

        self.stdout.write(self.style.SUCCESS(f"Experimental collection plan written: {json_path}"))
        self.stdout.write(self.style.SUCCESS(f"Markdown report written: {md_path}"))
        self.stdout.write("No external network requests were made.")

    def _operation_for_source(self, source: Source) -> tuple[str, list[str], bool]:
        if source.source_type == Source.SourceType.OFFICIAL_BRAND_SPECS:
            return "sync_specs", ["facts", "metadata", "link"], False
        if source.source_type in {
            Source.SourceType.OFFICIAL_SUPPORT_FIRMWARE,
            Source.SourceType.OFFICIAL_SUPPORT_COMPATIBILITY,
            Source.SourceType.OFFICIAL_SUPPORT_NOTICE,
        }:
            return "sync_support", ["facts", "metadata", "link"], False
        if source.source_type in {Source.SourceType.RETAILER_PRICE, Source.SourceType.PRICE_AGGREGATOR}:
            return "sync_prices", ["facts", "metadata", "price", "link"], False
        if source.source_type in {Source.SourceType.PROFESSIONAL_REVIEWS, Source.SourceType.PUBLIC_LENS_DATABASE}:
            return "summarize_reviews", ["metadata", "summary", "link"], False
        if source.source_type in {Source.SourceType.COMMUNITY_FORUM, Source.SourceType.COMMUNITY_UGC}:
            return "summarize_reviews", ["metadata", "summary", "link"], True
        return "audit_source", ["metadata", "link"], False

    def _job_type_for_operation(self, operation: str) -> str:
        return {
            "sync_specs": CrawlJob.JobType.SYNC_SPECS,
            "sync_support": CrawlJob.JobType.SYNC_SUPPORT,
            "sync_prices": CrawlJob.JobType.SYNC_PRICES,
            "summarize_reviews": CrawlJob.JobType.SUMMARIZE_REVIEWS,
        }.get(operation, CrawlJob.JobType.DISCOVER)

    def _markdown(self, report: dict) -> str:
        source_type_labels = {
            "community_forum": "论坛/社区",
            "community_ugc": "用户内容/视频社区",
            "official_brand_specs": "官网规格",
            "official_support_firmware": "官方支持/固件",
            "official_support_compatibility": "官方兼容性",
            "official_support_notice": "官方公告",
            "price_aggregator": "价格比较",
            "professional_reviews": "专业测评媒体",
            "public_lens_database": "公开镜头数据库",
            "retailer_price": "零售/二手价格",
        }
        lines = [
            "# Experimental Collection Round 2",
            "",
            f"Generated at: `{report['generated_at']}`",
            "",
            "This is a policy-gated, no-network collection readiness pass. It reads the local LensRate source registry and seed source items only. It does not crawl, fetch, scrape, mirror, or store third-party pages.",
            "",
            "## Summary",
            "",
            f"- Known sources in registry: {report['known_sources']}",
            f"- Seed lenses: {report['known_lenses']}",
            f"- Source-level allowed decisions: {report['decision_counts'].get('allowed', 0)}",
            f"- Source-level blocked decisions: {report['decision_counts'].get('blocked', 0)}",
            "- Blocked content by design: raw HTML, full text, user content, PII, images.",
            "",
            "## Source Type Coverage",
            "",
            "| Source type | Count |",
            "| --- | ---: |",
        ]
        for source_type, count in sorted(report["source_type_counts"].items()):
            lines.append(f"| {source_type_labels.get(source_type, source_type)} | {count} |")

        lines.extend(["", "## Lens-Specific Seed Item Readiness", "", "| Lens | Known items | Allowed | Blocked |", "| --- | ---: | ---: | ---: |"])
        for lens in report["lenses"]:
            lens_name = f"{lens['brand']} {lens['model_name']}".replace("|", "\\|")
            lines.append(f"| {lens_name} | {lens['known_source_items']} | {lens['allowed_items']} | {lens['blocked_items']} |")

        lines.extend(["", "## Top Block Reasons", "", "| Reason | Count |", "| --- | ---: |"])
        for reason, count in sorted(report["block_reasons"].items(), key=lambda item: item[1], reverse=True):
            lines.append(f"| {reason} | {count} |")

        lines.extend(
            [
                "",
                "## Product Implications",
                "",
                "- The score page should separate performance scores from source trust. Source trust is evidence quality, not a lens quality score.",
                "- Community/forum/video platforms are high-value for Chinese consumers, but they must remain a separate candidate layer until policy, robots/TOS review, and storage boundaries are approved.",
                "- The first real extractor should target official facts, support/firmware facts, professional-review metadata/summary, and price facts before any community signal.",
                "- Future UI should show evidence layers: community candidate signals, professional review summaries, price market signals, and official fact checks.",
                "- A real score should show whether it is seed/manual, policy-gated automated extraction, or human-reviewed extraction.",
            ]
        )
        return "\n".join(lines) + "\n"
