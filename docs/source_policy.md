# Source Policy

Every source needs a `SourcePolicy` before automated processing.

## Policy Status

- `draft`: recorded but not approved.
- `approved`: eligible for allowed operations.
- `suspended`: temporarily blocked.
- `rejected`: not eligible.

Only `approved` policies can pass `SourcePolicyGate`.

## Collection Modes

- `collect_facts`: structured facts such as official specs, support facts, and price facts.
- `collect_metadata_only`: links and lightweight metadata only.
- `summarize_only`: metadata plus LensRate-authored summaries; no full text storage.
- `link_only`: source link/citation only.
- `avoid`: blocked.

## Storage Defaults

Defaults are intentionally conservative:

- `store_raw_html = false`
- `store_full_text = false`
- `store_user_content = false`
- `pii_allowed = false`
- `policy_status = draft`

## Prohibited by Default

LensRate does not collect or store:

- third-party article full text,
- full review transcripts or whole-article translations,
- user comments or forum posts,
- private or login-gated content,
- user identity information,
- user images or sample originals,
- data accessed by bypassing login, CAPTCHA, anti-bot systems, or private app APIs.

## Public-Source And Copyright Statement

LensRate prioritizes publicly accessible sources and uses them for filtering, metadata, citation links, LensRate-authored summaries, and scoring signals. Review content should not be copied in full, mirrored, or translated as a complete replacement for the original source.

Non-public, semi-public, login-gated, app-only, or access-controlled sources are blocked from automated collection by default. If they are listed in the registry, they are candidates for manual links, future permission review, or authorized integration only.

Automated processing must be labeled as algorithmic filtering, aggregation, or summarization. Source links and processing boundaries should be visible so users understand that LensRate is not the original publisher.

If a rights holder believes any displayed metadata, summary, or citation is inappropriate, the project should remove or correct the content promptly and apologize where appropriate. This is an operational commitment, not permission to ignore source terms or copyright.

## Gate Checks

`SourcePolicyGate` blocks when:

- source is inactive,
- no current approved policy exists,
- collection mode does not allow the operation,
- requested fields are blocked or outside allowed fields,
- raw HTML, full text, user content, or PII are requested without explicit policy permission,
- collection mode is `avoid`.
