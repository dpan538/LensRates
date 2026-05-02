from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import quote_plus

from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Lens
from ingestion.models import CrawlJob, CrawlLog
from ingestion.services.source_policy_gate import SourcePolicyGate
from pricing.models import PriceSnapshot
from sources.models import Source, SourceItem


BRAND_OFFICIAL_SOURCES = {
    "Sony": "Sony China official product/spec",
    "Canon": "Canon China official product/spec",
    "Nikon": "Nikon China official product/spec",
    "Fujifilm": "Fujifilm X China official product/spec",
    "Sigma": "Sigma China official product/spec",
    "Tamron": "Tamron China official product/spec",
    "Panasonic": "Panasonic China official product/spec",
    "Leica": "Leica China official product/spec",
}

CHINA_REVIEW_SOURCES = [
    ("ZOL Lens Database", SourceItem.ItemType.DATABASE_ENTRY, "中关村在线镜头资料"),
    ("Fengniao / 蜂鸟网 reviews", SourceItem.ItemType.REVIEW, "蜂鸟网测评入口"),
    ("Xitek / 色影无忌 editorial reviews", SourceItem.ItemType.REVIEW, "色影无忌编辑内容"),
]

CHINA_PRICE_SOURCE = "JD camera and lens marketplace"
USD_TO_CNY = Decimal("7.25")


class Command(BaseCommand):
    help = "Attach approved Chinese source items and CNY reference prices to seed lenses without external network access."

    def handle(self, *args, **options):
        gate = SourcePolicyGate()
        created_items = 0
        updated_prices = 0
        blocked = 0

        for lens in Lens.objects.order_by("brand", "model_name"):
            sources_to_attach = []
            official_name = BRAND_OFFICIAL_SOURCES.get(lens.brand)
            if official_name:
                sources_to_attach.append((official_name, SourceItem.ItemType.PRODUCT_PAGE, f"{lens.brand} 中国官网"))
            sources_to_attach.extend(CHINA_REVIEW_SOURCES)
            sources_to_attach.append((CHINA_PRICE_SOURCE, SourceItem.ItemType.PRICE_PAGE, "京东价格入口"))

            for source_name, item_type, label in sources_to_attach:
                source = Source.objects.get(source_name=source_name)
                job = CrawlJob.objects.create(
                    source=source,
                    job_type=CrawlJob.JobType.IMPORT_SEED,
                    scope_label=f"{lens.model_name} Chinese context",
                    scope_json={"lens_id": lens.id, "no_network": True, "source_name": source_name},
                    status=CrawlJob.Status.RUNNING,
                    requested_by="attach_china_seed_context",
                    started_at=timezone.now(),
                    config_json={"operation": "import_seed", "requested_fields": ["metadata", "link", "facts"]},
                )
                decision = gate.check(
                    source=source,
                    operation="import_seed",
                    requested_fields=["metadata", "link"],
                    wants_raw_html=False,
                    wants_full_text=False,
                    wants_user_content=False,
                    wants_pii=False,
                    crawl_job=job,
                    item_url=source.base_url,
                )
                job.finished_at = timezone.now()
                if not decision.allowed:
                    blocked += 1
                    job.status = CrawlJob.Status.BLOCKED
                    job.save()
                    continue

                canonical_url = self._source_url(source, lens, item_type)
                item, created = SourceItem.objects.update_or_create(
                    source=source,
                    lens=lens,
                    canonical_url=canonical_url,
                    defaults={
                        "item_type": item_type,
                        "title": f"{label}：{lens.brand} {lens.model_name}",
                        "language": source.language,
                        "metadata_json": {
                            "prepared_by": "LensRate",
                            "network_accessed": False,
                            "display_region": "CN",
                        },
                        "derived_summary": "",
                        "citation_label": label,
                        "source_status": SourceItem.SourceStatus.ACTIVE,
                    },
                )
                created_items += int(created)
                job.status = CrawlJob.Status.SUCCEEDED
                job.items_processed = 1
                job.save()
                CrawlLog.objects.create(
                    crawl_job=job,
                    source=source,
                    level=CrawlLog.Level.INFO,
                    message="Chinese context source item prepared from local registry; no external network request was made.",
                    item_url=canonical_url,
                    context_json={"source_item_id": item.id, "network_accessed": False},
                )

                if source_name == CHINA_PRICE_SOURCE:
                    updated_prices += self._upsert_cny_price(lens, source, item)

        self.stdout.write(self.style.SUCCESS(f"Chinese context ready: {created_items} source items created, {updated_prices} CNY prices updated, {blocked} blocked."))
        self.stdout.write("No external network requests were made.")

    def _source_url(self, source: Source, lens: Lens, item_type: str) -> str:
        query = quote_plus(f"{lens.brand} {lens.model_name}")
        if source.source_name == CHINA_PRICE_SOURCE:
            return f"https://search.jd.com/Search?keyword={query}"
        if source.source_name == "ZOL Lens Database":
            return f"https://lens.zol.com.cn/"
        if item_type == SourceItem.ItemType.REVIEW:
            return source.base_url
        return source.base_url

    def _upsert_cny_price(self, lens: Lens, source: Source, item: SourceItem) -> int:
        existing = lens.price_snapshots.order_by("-captured_at").first()
        if existing:
            amount = Decimal(existing.price_amount)
            if existing.currency == "USD":
                cny = (amount * USD_TO_CNY).quantize(Decimal("10"), rounding=ROUND_HALF_UP)
            elif existing.currency == "CNY":
                cny = amount
            else:
                cny = amount
        elif lens.official_msrp_amount:
            cny = Decimal(lens.official_msrp_amount)
        else:
            cny = Decimal("0")

        if cny <= 0:
            return 0

        PriceSnapshot.objects.update_or_create(
            lens=lens,
            source=source,
            source_item=item,
            retailer_name="京东",
            currency="CNY",
            condition=PriceSnapshot.Condition.NEW,
            defaults={
                "region": "CN",
                "price_amount": cny,
                "list_price_amount": cny,
                "stock_status": PriceSnapshot.StockStatus.UNKNOWN,
                "shipping_included": None,
                "captured_at": timezone.now(),
                "product_url": item.canonical_url,
                "notes": "人民币参考价，用于国内页面展示；后续由正式价格采集器更新。",
            },
        )
        return 1
