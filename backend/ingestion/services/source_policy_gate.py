from dataclasses import dataclass
from datetime import date
from typing import Iterable

from django.db.models import Q

from ingestion.models import CrawlJob, CrawlLog
from sources.models import Source, SourcePolicy


@dataclass(frozen=True)
class SourcePolicyDecision:
    allowed: bool
    reason: str
    policy_id: int | None
    collection_mode: str | None


class SourcePolicyGate:
    OPERATION_MODES = {
        "audit_source": {"collect_facts", "collect_metadata_only", "summarize_only", "link_only"},
        "import_seed": {"collect_facts", "collect_metadata_only", "summarize_only", "link_only"},
        "sync_specs": {"collect_facts"},
        "sync_support": {"collect_facts", "collect_metadata_only"},
        "sync_prices": {"collect_facts"},
        "summarize_reviews": {"summarize_only"},
        "build_features": {"collect_facts", "collect_metadata_only", "summarize_only"},
        "recompute_scores": {"collect_facts", "collect_metadata_only", "summarize_only", "link_only"},
    }

    def check(
        self,
        *,
        source: Source,
        operation: str,
        requested_fields: Iterable[str] | None = None,
        wants_raw_html: bool = False,
        wants_full_text: bool = False,
        wants_user_content: bool = False,
        wants_pii: bool = False,
        crawl_job: CrawlJob | None = None,
        item_url: str = "",
    ) -> SourcePolicyDecision:
        requested = set(requested_fields or [])
        decision = self._check(
            source=source,
            operation=operation,
            requested_fields=requested,
            wants_raw_html=wants_raw_html,
            wants_full_text=wants_full_text,
            wants_user_content=wants_user_content,
            wants_pii=wants_pii,
        )
        if not decision.allowed:
            CrawlLog.objects.create(
                crawl_job=crawl_job,
                source=source,
                level=CrawlLog.Level.WARNING,
                message=f"SourcePolicyGate blocked {operation}: {decision.reason}",
                item_url=item_url,
                context_json={
                    "operation": operation,
                    "requested_fields": sorted(requested),
                    "policy_id": decision.policy_id,
                    "collection_mode": decision.collection_mode,
                },
            )
            if crawl_job:
                crawl_job.status = CrawlJob.Status.BLOCKED
                crawl_job.items_skipped += 1
                crawl_job.save(update_fields=["status", "items_skipped", "updated_at"])
        return decision

    def _check(
        self,
        *,
        source: Source,
        operation: str,
        requested_fields: set[str],
        wants_raw_html: bool,
        wants_full_text: bool,
        wants_user_content: bool,
        wants_pii: bool,
    ) -> SourcePolicyDecision:
        if not source.active:
            return SourcePolicyDecision(False, "source is inactive", None, None)

        policy = self._current_policy(source)
        if policy is None:
            return SourcePolicyDecision(False, "no current approved source policy", None, None)

        if policy.policy_status != SourcePolicy.PolicyStatus.APPROVED:
            return SourcePolicyDecision(False, "policy_status is not approved", policy.id, policy.collection_mode)

        if policy.collection_mode == SourcePolicy.CollectionMode.AVOID:
            return SourcePolicyDecision(False, "collection_mode is avoid", policy.id, policy.collection_mode)

        allowed_modes = self.OPERATION_MODES.get(operation)
        if not allowed_modes:
            return SourcePolicyDecision(False, f"unknown operation {operation}", policy.id, policy.collection_mode)
        if policy.collection_mode not in allowed_modes:
            return SourcePolicyDecision(
                False,
                f"collection_mode {policy.collection_mode} does not allow {operation}",
                policy.id,
                policy.collection_mode,
            )

        allowed_fields = set(policy.allowed_fields or [])
        blocked_fields = set(policy.blocked_fields or [])
        blocked_requested = requested_fields & blocked_fields
        if blocked_requested:
            return SourcePolicyDecision(
                False,
                f"requested blocked fields: {', '.join(sorted(blocked_requested))}",
                policy.id,
                policy.collection_mode,
            )
        if requested_fields and allowed_fields and not requested_fields.issubset(allowed_fields):
            missing = requested_fields - allowed_fields
            return SourcePolicyDecision(
                False,
                f"requested fields are not allowed: {', '.join(sorted(missing))}",
                policy.id,
                policy.collection_mode,
            )

        flag_checks = [
            (wants_raw_html and not policy.store_raw_html, "raw HTML storage is not allowed"),
            (wants_full_text and not policy.store_full_text, "full text storage is not allowed"),
            (wants_user_content and not policy.store_user_content, "user content storage is not allowed"),
            (wants_pii and not policy.pii_allowed, "PII storage is not allowed"),
        ]
        for failed, reason in flag_checks:
            if failed:
                return SourcePolicyDecision(False, reason, policy.id, policy.collection_mode)

        return SourcePolicyDecision(True, "allowed", policy.id, policy.collection_mode)

    def _current_policy(self, source: Source) -> SourcePolicy | None:
        today = date.today()
        return (
            SourcePolicy.objects.filter(source=source, policy_status=SourcePolicy.PolicyStatus.APPROVED)
            .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=today))
            .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=today))
            .order_by("-effective_from", "-created_at")
            .first()
        )
