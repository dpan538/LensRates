from ingestion.extractors.base import ExtractorRequest, ExtractorResult


class MockExtractor:
    slug = "mock_seed_extractor"

    def extract(self, request: ExtractorRequest) -> ExtractorResult:
        return ExtractorResult(
            source_item_data={
                "canonical_url": request.url,
                "metadata_json": {"mock": True, "note": "No network access; seed/manual placeholder only."},
            }
        )
