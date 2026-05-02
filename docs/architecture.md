# Architecture

LensRate is a source-governed lens scoring platform. It is not a forum crawler or review mirror.

## Django Apps

- `catalog`: canonical lens identity, aliases, and structured specs.
- `sources`: source registry, policy records, and source items.
- `pricing`: low-frequency price snapshots.
- `scoring`: extracted features, score rows, use-case scores, and explanations.
- `ingestion`: crawl/import audit jobs, source policy gate, seed import, and future extractor interfaces.
- `api`: read-only REST serializers, routes, filtering, search, and leaderboard endpoints.

## Data Flow

```text
seed/manual sources
  -> SourcePolicyGate
  -> SourceItem
  -> LensSpec / PriceSnapshot / ExtractedFeature
  -> scoring v0
  -> LensScore / UseCaseScore / ScoreExplanation
  -> read-only REST API
  -> localhost:4000 dashboard
```

## Source Policy Gate

All automated processing enters through `ingestion.services.source_policy_gate.SourcePolicyGate`.

The gate checks source activity, approved current policy, collection mode, allowed/blocked fields, and storage flags for raw HTML, full text, user content, and PII. Blocked attempts write `CrawlLog` audit rows.

## No Formal Crawler Yet

This round intentionally ships no crawler and performs no external batch collection. The project only imports curated seed YAML and manual/mock features. This keeps the schema, policy model, and scoring path stable before live extractors are introduced.

## Future Extractor Framework

`ingestion.extractors.base` defines `ExtractorRequest`, `ExtractorResult`, and `SourceExtractor`. Future official spec/support/price extractors should:

- pass `SourcePolicyGate` before any work,
- output normalized facts, not business scores,
- avoid raw/full-text storage unless policy explicitly allows it,
- write traceable `SourceItem` links for every downstream feature.
