# Experimental Collection Round 2

Generated at: `2026-05-01T12:05:30.962276+00:00`

This is a policy-gated, no-network collection readiness pass. It reads the local LensRate source registry and seed source items only. It does not crawl, fetch, scrape, mirror, or store third-party pages.

## Summary

- Known sources in registry: 83
- Seed lenses: 16
- Source-level allowed decisions: 64
- Source-level blocked decisions: 19
- Blocked content by design: raw HTML, full text, user content, PII, images.

## Source Type Coverage

| Source type | Count |
| --- | ---: |
| 论坛/社区 | 9 |
| 用户内容/视频社区 | 6 |
| 官网规格 | 16 |
| 官方支持/固件 | 8 |
| 价格比较 | 4 |
| 专业测评媒体 | 21 |
| 公开镜头数据库 | 4 |
| 零售/二手价格 | 15 |

## Lens-Specific Seed Item Readiness

| Lens | Known items | Allowed | Blocked |
| --- | ---: | ---: | ---: |
| Canon RF 24-70mm F2.8 L IS USM | 4 | 4 | 0 |
| Canon RF 50mm F1.8 STM | 4 | 4 | 0 |
| Fujifilm XF16-55mmF2.8 R LM WR II | 4 | 4 | 0 |
| Fujifilm XF33mmF1.4 R LM WR | 4 | 4 | 0 |
| Leica APO-Summicron-SL 35 f/2 ASPH. | 4 | 4 | 0 |
| Leica Summicron-SL 35 f/2 ASPH. | 4 | 4 | 0 |
| Nikon NIKKOR Z 24-70mm f/2.8 S | 4 | 4 | 0 |
| Nikon NIKKOR Z 50mm f/1.8 S | 4 | 4 | 0 |
| Panasonic LUMIX S 50mm F1.8 | 4 | 4 | 0 |
| Panasonic LUMIX S PRO 24-70mm F2.8 | 4 | 4 | 0 |
| Sigma 24-70mm F2.8 DG DN II \| Art | 4 | 4 | 0 |
| Sigma 56mm F1.4 DC DN \| Contemporary | 4 | 4 | 0 |
| Sony FE 24-70mm F2.8 GM II | 4 | 4 | 0 |
| Sony FE 50mm F1.4 GM | 4 | 4 | 0 |
| Tamron 17-50mm F/4 Di III VXD | 4 | 4 | 0 |
| Tamron 28-75mm F/2.8 Di III VXD G2 | 4 | 4 | 0 |

## Top Block Reasons

| Reason | Count |
| --- | ---: |
| no current approved source policy | 19 |

## Product Implications

- The score page should separate performance scores from source trust. Source trust is evidence quality, not a lens quality score.
- Community/forum/video platforms are high-value for Chinese consumers, but they must remain a separate candidate layer until policy, robots/TOS review, and storage boundaries are approved.
- The first real extractor should target official facts, support/firmware facts, professional-review metadata/summary, and price facts before any community signal.
- Future UI should show evidence layers: community candidate signals, professional review summaries, price market signals, and official fact checks.
- A real score should show whether it is seed/manual, policy-gated automated extraction, or human-reviewed extraction.
