# Source Collection Attempt Round 2

Date: 2026-05-01

Scope: source-level reconnaissance only. This pass did not run a crawler, did not bulk fetch pages, did not access login-gated content, did not collect forum comments, did not store third-party article text, user identity, user images, or private API content.

## Outcome

The planned source list is usable as a staged intake map, but not all sources should be treated equally. LensRate should prioritize human judgment signals for product scoring while keeping official sources as factual cross-checks:

1. Chinese/community discussion: highest product insight, highest compliance risk. Keep draft/link-only until a reviewed summarization policy exists.
2. Professional review media and magazines: best near-term human judgment layer. Use metadata, citation links, and our own summaries only.
3. Shopping and used-gear sites: useful for price, availability, condition, and market signals. Current mode remains price facts only.
4. Official product/support sources: useful for specifications, firmware/support, and compatibility facts. These should not dominate opinion scores.

## Attempted Source Map

| Source | Type | Attempt Result | Next Intake Mode |
| --- | --- | --- | --- |
| Sony official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Canon official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Nikon official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Fujifilm official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Sigma official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Tamron official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Panasonic official product/spec | official_brand_specs | Public official/support source identified. Needs source-specific URL normalization before extractor. | collect_facts |
| Leica official product/spec | official_brand_specs | Public official source identified. Suitable for facts only. | collect_facts |
| Sony support/firmware | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Canon support/firmware | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Nikon Download Center | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Fujifilm firmware/support | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Sigma support/news | official_support_firmware | Public support/news source identified. Firmware/support metadata only. | collect_facts |
| Tamron firmware/support | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Panasonic support/firmware | official_support_firmware | Public support source identified. Firmware/support metadata only. | collect_facts |
| Leica downloads/support | official_support_firmware | Public downloads/support source identified. Firmware/support metadata only. | collect_facts |
| DPReview | professional_reviews | Public review and forum ecosystem identified. Reviews can be summarized; forums remain high risk. | summarize_only for reviews; link_only/draft for forums |
| OpticalLimits | professional_reviews | Public lens review source identified. Use citation metadata and own summaries only. | summarize_only |
| LensTip | professional_reviews | Public lens review source identified. Use citation metadata and own summaries only. | summarize_only |
| The Digital Picture | professional_reviews | Public camera/lens review source identified. Use citation metadata and own summaries only. | summarize_only |
| PetaPixel Reviews | professional_reviews | Public review source identified. Better for editorial camera/lens coverage than structured specs. | summarize_only |
| ePHOTOzine Reviews | professional_reviews | Public review source identified, including current camera/lens reviews. Do not store article text or community images. | summarize_only |
| Photography Blog Reviews | professional_reviews | Public review source identified. Use citation metadata and own summaries only. | summarize_only |
| Amateur Photographer Reviews | professional_reviews | Public review/magazine source identified. Use citation metadata and own summaries only. | summarize_only |
| TechRadar Camera Reviews | professional_reviews | Public camera review source identified. Useful when camera model support is added. | summarize_only |
| Digital Camera World Reviews | professional_reviews | Public camera/lens review source identified. Use citation metadata and own summaries only. | summarize_only |
| B&H | retailer_price | Public retail source identified. Use price, availability, product URL only; block reviews/Q&A/user content. | collect_facts |
| Adorama | retailer_price | Public retail source identified. Use price, availability, product URL only; block reviews/Q&A/user content. | collect_facts |
| Idealo | price_aggregator | Public price aggregation source identified. Use low-frequency price facts only. | collect_facts |
| MPB | retailer_price | Public used-gear marketplace identified. Useful for used price/condition snapshots; product images and seller/user data blocked. | collect_facts |
| KEH | retailer_price | Public used-gear marketplace identified. Useful for used price/condition snapshots; product images and seller/user data blocked. | collect_facts |
| Wex Photo Video | retailer_price | Public retailer identified. Use price, availability, product URL only; block reviews/Q&A/user content. | collect_facts |
| Xitek / 色影无忌 forums | community_forum | Public Chinese photography community identified. Very relevant to Chinese consumers, but user-generated content risk is high. No content collection this round. | draft; link_only or summarize_only after review |
| DPReview Forums | community_forum | Public forum source identified. High user-content risk. No content collection this round. | draft; link_only or summarize_only after review |
| ePHOTOzine Forums | community_forum | Public forum/community source identified. High user-content and image risk. No content collection this round. | draft; link_only or summarize_only after review |

## Human-Signal Priority

For product scoring, the future extractor order should be:

1. Professional review summaries: optics, autofocus, handling, build, value, sample caveats.
2. Chinese community topic summaries: recurring praise/complaints, repair/failure anecdotes, copy variation, long-term ownership themes.
3. Shopping and used-market signals: price trend, used condition bands, availability, return/open-box signals where allowed.
4. Official facts: specification validation, firmware history, compatibility, support availability.

## Guardrails For Future Extractors

- All extractors must call `SourcePolicyGate` before doing work.
- Community and forum sources must not store raw HTML, full text, user comments, user names, avatars, images, or login-gated pages.
- Retail sources must keep review/Q&A/user-generated sections out of the allowed field set unless a separate policy review approves summary-only handling.
- Professional review sources should store only metadata, canonical URL, citation label, and LensRate-authored summaries.
- Official sources can supply facts, but UI should not imply they are human preference evidence.

## Recommended Next Technical Step

Add a `source_audit` management command that records policy-gated audit jobs without downloading pages in bulk. The command should emit `CrawlJob`/`CrawlLog` rows for:

- policy gate result,
- source category,
- permitted fields,
- blocked fields,
- next extractor interface,
- TODO for robots/TOS review.

This preserves a traceable intake workflow while keeping the current platform crawler-free.
