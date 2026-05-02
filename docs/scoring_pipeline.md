# Scoring Pipeline

Scoring v0 lives in `scoring/services/scoring_v0.py`.

## Inputs

The scorer uses `ExtractedFeature` rows only. Seed/manual features are clearly labeled with `extraction_method` and `rationale`.

Key MVP inputs include:

- optical summary score
- AF/handling summary score
- value signal score
- weight
- weather sealing
- stabilization
- close-focus score
- firmware/support signal
- data coverage signal
- seed price snapshot

## Confidence Shrinkage

Sparse evidence is pulled toward neutral:

```text
displayed_score = baseline * (1 - confidence) + raw_score * confidence
```

Baselines:

- performance scores: `60`
- reliability risk: `35`
- user reputation: not used in MVP

## Overall

MVP does not synthesize community reputation. Overall v0 uses:

```text
overall_raw =
  0.35 * optical_score +
  0.25 * autofocus_handling_score +
  0.20 * value_score +
  0.15 * use_case_fit_score +
  0.05 * (100 - reliability_risk_score)
```

Then:

```text
overall_score = 60 * (1 - data_confidence) + overall_raw * data_confidence
```

## Reliability Risk Direction

`reliability_risk_score` is a risk score. Higher is worse. Overall uses:

```text
reliability_component = 100 - reliability_risk_score
```

The API and frontend label this explicitly.

## Explanations

Every `LensScore` produces explanations for:

- overall
- optical
- autofocus_handling
- value
- use_case_fit
- reliability_risk
- data_confidence

Each explanation stores supporting feature IDs and source item IDs.
