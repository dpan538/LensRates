export type LensScore = {
  id: number;
  scoring_version: string;
  overall_score: string;
  optical_score: string;
  autofocus_handling_score: string;
  value_score: string;
  user_reputation_score: string | null;
  use_case_fit_score: string;
  reliability_risk_score: string;
  data_confidence_score: string;
  computed_at: string;
  notes: string;
};

export type LensListItem = {
  id: number;
  brand: string;
  line_name: string;
  model_name: string;
  normalized_name: string;
  mount: string;
  sensor_format: string;
  lens_type: string;
  focal_length_label: string;
  max_aperture_label: string;
  release_date: string | null;
  official_msrp_amount: string | null;
  official_msrp_currency: string;
  primary_official_url: string;
  latest_score: LensScore | null;
};

export type Feature = {
  id: number;
  feature_category: string;
  feature_name: string;
  source_label: string;
  feature_value_numeric: string | null;
  feature_value_text: string;
  feature_unit: string;
  extraction_method: string;
  confidence_score: string;
  rationale: string;
};

export type SourcePolicy = {
  policy_status: string;
  collection_mode: string;
  store_raw_html: boolean;
  store_full_text: boolean;
  store_user_content: boolean;
  pii_allowed: boolean;
};

export type Source = {
  id: number;
  source_name: string;
  source_type: string;
  organization_name: string;
  base_url: string;
  language: string;
  region: string;
  source_risk_level: string;
  default_usage_mode: string;
  active: boolean;
  login_required: boolean;
  latest_policy: SourcePolicy | null;
};

export type SourceItem = {
  id: number;
  source: Source;
  item_type: string;
  canonical_url: string;
  title: string;
  derived_summary: string;
  citation_label: string;
};

export type ScoreExplanation = {
  id: number;
  score_name: string;
  explanation_text: string;
  confidence_note: string;
};

export type UseCaseScore = {
  id: number;
  use_case_name: string;
  score: string;
  confidence_score: string;
  rationale_summary: string;
};

export type PriceSnapshot = {
  id: number;
  source_name: string;
  retailer_name: string;
  region: string;
  currency: string;
  price_amount: string;
  list_price_amount: string | null;
  stock_status: string;
  condition: string;
  shipping_included: boolean | null;
  captured_at: string;
  product_url: string;
  notes: string;
};

export type LensDetail = LensListItem & {
  aliases: Array<{ alias_text: string; alias_type: string; locale: string }>;
  specs: Record<string, unknown[]>;
  price_snapshots: PriceSnapshot[];
  sources: SourceItem[];
  features: Record<string, Feature[]>;
  scores: LensScore[];
  use_case_scores: UseCaseScore[];
  score_explanations: ScoreExplanation[];
};
