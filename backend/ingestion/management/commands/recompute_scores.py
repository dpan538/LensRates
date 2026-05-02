from django.core.management.base import BaseCommand

from catalog.models import Lens
from scoring.services.scoring_v0 import ScoringV0


class Command(BaseCommand):
    help = "Recompute scoring v0 LensScore, UseCaseScore, and ScoreExplanation rows."

    def handle(self, *args, **options):
        scorer = ScoringV0()
        count = 0
        for lens in Lens.objects.all():
            bundle = scorer.recompute_lens(lens)
            count += 1
            self.stdout.write(f"{lens}: overall={bundle.lens_score.overall_score}, risk={bundle.lens_score.reliability_risk_score} (higher risk is worse)")
        self.stdout.write(self.style.SUCCESS(f"Recomputed scores for {count} lenses."))
