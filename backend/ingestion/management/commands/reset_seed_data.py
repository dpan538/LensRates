from django.core.management.base import BaseCommand

from catalog.models import Lens, LensAlias, LensSpec
from ingestion.models import CrawlJob, CrawlLog
from pricing.models import PriceSnapshot
from scoring.models import ExtractedFeature, LensScore, ScoreExplanation, UseCaseScore
from sources.models import Source, SourceItem, SourcePolicy


class Command(BaseCommand):
    help = "Delete seed-imported data while preserving migrations and schema."

    def handle(self, *args, **options):
        ScoreExplanation.objects.all().delete()
        UseCaseScore.objects.all().delete()
        LensScore.objects.all().delete()
        ExtractedFeature.objects.all().delete()
        PriceSnapshot.objects.all().delete()
        LensSpec.objects.all().delete()
        LensAlias.objects.all().delete()
        SourceItem.objects.all().delete()
        CrawlLog.objects.all().delete()
        CrawlJob.objects.all().delete()
        Lens.objects.all().delete()
        SourcePolicy.objects.all().delete()
        Source.objects.all().delete()
        self.stdout.write(self.style.SUCCESS("Seed data reset complete. Migrations and schema were not touched."))
