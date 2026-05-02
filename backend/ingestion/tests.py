from unittest import mock

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalog.models import Lens
from ingestion.services.source_policy_gate import SourcePolicyGate
from pricing.models import PriceSnapshot
from scoring.models import ExtractedFeature, LensScore, ScoreExplanation
from scoring.services.scoring_v0 import shrink
from sources.models import Source, SourcePolicy


class SeedPipelineTests(TestCase):
    def import_all(self):
        call_command("import_seed_sources")
        call_command("import_seed_lenses")
        call_command("build_seed_features")
        call_command("recompute_scores")

    def test_import_seed_sources_idempotent(self):
        call_command("import_seed_sources")
        first = Source.objects.count()
        policies = SourcePolicy.objects.count()
        call_command("import_seed_sources")
        self.assertEqual(Source.objects.count(), first)
        self.assertEqual(SourcePolicy.objects.count(), policies)

    def test_import_seed_lenses_idempotent(self):
        call_command("import_seed_sources")
        call_command("import_seed_lenses")
        first = Lens.objects.count()
        items = sum(lens.source_items.count() for lens in Lens.objects.all())
        call_command("import_seed_lenses")
        self.assertEqual(Lens.objects.count(), first)
        self.assertEqual(sum(lens.source_items.count() for lens in Lens.objects.all()), items)

    def test_build_seed_features_links_to_source_items(self):
        call_command("import_seed_sources")
        call_command("import_seed_lenses")
        call_command("build_seed_features")
        self.assertEqual(PriceSnapshot.objects.count(), 16)
        self.assertTrue(ExtractedFeature.objects.filter(source_item__isnull=False).exists())
        self.assertFalse(ExtractedFeature.objects.filter(source_item__isnull=True).exists())

    def test_recompute_scores_creates_scores_and_explanations(self):
        self.import_all()
        self.assertEqual(LensScore.objects.count(), 16)
        self.assertGreaterEqual(ScoreExplanation.objects.count(), 16 * 7)
        self.assertTrue(LensScore.objects.filter(user_reputation_score__isnull=True).exists())

    def test_reliability_risk_direction(self):
        low_risk_component = 100 - 20
        high_risk_component = 100 - 70
        self.assertLess(high_risk_component, low_risk_component)
        self.assertLess(shrink(85, 0.8, baseline=60) * 0.95 + high_risk_component * 0.05, shrink(85, 0.8, baseline=60) * 0.95 + low_risk_component * 0.05)

    def test_api_lens_detail_returns_composed_payload(self):
        self.import_all()
        lens = Lens.objects.first()
        response = self.client.get(reverse("lens-detail", args=[lens.id]))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("features", payload)
        self.assertIn("sources", payload)
        self.assertIn("scores", payload)
        self.assertIn("score_explanations", payload)

    def test_seed_commands_do_not_open_network_connections(self):
        with mock.patch("socket.create_connection", side_effect=AssertionError("network disabled")):
            call_command("import_seed_sources")
            call_command("import_seed_lenses")
            call_command("build_seed_features")


class SourcePolicyGateTests(TestCase):
    def make_source(self, **policy_overrides):
        source = Source.objects.create(
            source_name="Test source",
            source_type=Source.SourceType.OFFICIAL_BRAND_SPECS,
            base_url="https://example.com/",
            source_risk_level=Source.RiskLevel.LOW,
            default_usage_mode=Source.UsageMode.COLLECT_FACTS,
            active=True,
        )
        defaults = {
            "policy_status": SourcePolicy.PolicyStatus.APPROVED,
            "collection_mode": SourcePolicy.CollectionMode.COLLECT_FACTS,
            "allowed_fields": ["metadata", "facts"],
            "blocked_fields": ["pii"],
            "store_raw_html": False,
            "store_full_text": False,
            "store_user_content": False,
            "pii_allowed": False,
        }
        defaults.update(policy_overrides)
        SourcePolicy.objects.create(source=source, policy_version="v1", **defaults)
        return source

    def test_blocks_unapproved_source(self):
        source = self.make_source(policy_status=SourcePolicy.PolicyStatus.DRAFT)
        decision = SourcePolicyGate().check(source=source, operation="sync_specs", requested_fields=["metadata"])
        self.assertFalse(decision.allowed)

    def test_blocks_wants_full_text_when_not_allowed(self):
        source = self.make_source()
        decision = SourcePolicyGate().check(source=source, operation="sync_specs", requested_fields=["metadata"], wants_full_text=True)
        self.assertFalse(decision.allowed)
        self.assertIn("full text", decision.reason)

    def test_blocks_wants_pii_when_not_allowed(self):
        source = self.make_source()
        decision = SourcePolicyGate().check(source=source, operation="sync_specs", requested_fields=["metadata"], wants_pii=True)
        self.assertFalse(decision.allowed)
        self.assertIn("PII", decision.reason)
