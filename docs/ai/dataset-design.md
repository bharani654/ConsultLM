# Dataset Design

ConsultLM needs a production-ready, auditable dataset for consultation comment sentiment analysis.

The dataset should support several related annotation tasks:

- Sentiment classification.
- Emotion classification.
- Topic and category classification.
- Recommendation and actionability classification.
- Human annotation quality control.
- Future train, validation, and test splitting.

The schema below is intentionally broader than the first model will need. This allows the project to collect richer labels while future models can choose a smaller subset of columns.

## Canonical Dataset Format

Use a tabular format such as CSV or Parquet for the canonical dataset.

Recommended column order:

```text
record_id,source_id,source_name,source_url,source_type,collection_date,language,country,region,consultation_domain,consultation_topic,comment_text,comment_text_clean,contains_personal_data,redaction_status,text_length_chars,text_length_words,sentiment_label,sentiment_confidence,emotion_primary,emotion_secondary,emotion_intensity,topic_primary,topic_secondary,recommendation_label,recommendation_target,urgency_label,actionability_label,annotation_status,annotator_id,reviewer_id,annotation_round,label_source,label_notes,split,created_at,updated_at
```

## Column Definitions

### Identity and Provenance

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `record_id` | Yes | string | Stable unique identifier for this dataset row. It should not change after the record is created. |
| `source_id` | Optional | string | Identifier from the original data source, if one exists. This helps trace rows back to source systems without replacing `record_id`. |
| `source_name` | Yes | string | Human-readable source name, such as `local_consultation_export`, `cfpb_complaints`, or `manual_entry`. |
| `source_url` | Optional | string | Public URL or internal reference for the source dataset or consultation page. Leave blank when unavailable or sensitive. |
| `source_type` | Yes | enum | Origin type for the row. Allowed values: `public_consultation`, `survey`, `complaint`, `review`, `synthetic_placeholder`, `external_reference`. |
| `collection_date` | Optional | date | Date the comment was collected or exported. Use ISO format: `YYYY-MM-DD`. |

### Locale and Domain Context

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `language` | Yes | string | ISO-style language code. The initial expected value is `en`. |
| `country` | Optional | string | Country associated with the consultation or respondent context, if known. |
| `region` | Optional | string | State, province, city, council area, or other regional grouping, if available and safe to store. |
| `consultation_domain` | Yes | enum | Broad domain of the consultation. Examples: `healthcare`, `education`, `transport`, `housing`, `environment`, `finance`, `public_safety`, `digital_services`, `other`. |
| `consultation_topic` | Optional | string | More specific subject within the domain, such as `bus_routes`, `school_meals`, or `planning_policy`. |

### Text Content

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `comment_text` | Yes | string | Original consultation comment text after approved privacy review. Preserve meaning and wording as much as possible. |
| `comment_text_clean` | Optional | string | Cleaned text used for future modeling. Keep this separate from the original text so cleaning choices remain auditable. |
| `contains_personal_data` | Yes | boolean | Indicates whether the original source appeared to contain personal data before redaction or review. |
| `redaction_status` | Yes | enum | Privacy handling status. Allowed values: `not_required`, `redacted`, `needs_review`, `rejected_sensitive`. |
| `text_length_chars` | Optional | integer | Character count for validation and analysis. |
| `text_length_words` | Optional | integer | Word count for validation and analysis. |

### Sentiment Labels

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `sentiment_label` | Yes | enum | Overall sentiment toward the consultation subject. See the sentiment label taxonomy below. |
| `sentiment_confidence` | Yes | decimal | Human confidence score from `0.00` to `1.00`. This measures labeling confidence, not model confidence. |

### Emotion Labels

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `emotion_primary` | Optional | enum | Dominant emotion expressed in the comment. Use `none` when no emotion is visible. |
| `emotion_secondary` | Optional | enum list | Additional emotions present in the comment. Store as a delimited list or array depending on file format. |
| `emotion_intensity` | Optional | enum | Strength of emotional expression. Allowed values: `none`, `low`, `medium`, `high`. |

### Topic and Category Labels

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `topic_primary` | Yes | enum | Main topic category for the comment. See topic taxonomy below. |
| `topic_secondary` | Optional | enum list | Additional topic categories when one comment covers multiple issues. |

### Recommendation Labels

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `recommendation_label` | Yes | enum | Whether the comment includes a recommendation, request, warning, or no recommendation. |
| `recommendation_target` | Optional | string | The target of the recommendation, such as `policy_change`, `service_improvement`, `communication`, or `funding`. |
| `urgency_label` | Optional | enum | Time sensitivity of the recommendation. Allowed values: `none`, `low`, `medium`, `high`, `critical`. |
| `actionability_label` | Optional | enum | How directly an organization could act on the comment. Allowed values: `not_actionable`, `partly_actionable`, `actionable`, `requires_follow_up`. |

### Annotation Metadata

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `annotation_status` | Yes | enum | Current annotation state. Allowed values: `unlabeled`, `draft`, `labeled`, `reviewed`, `adjudicated`, `rejected`. |
| `annotator_id` | Optional | string | Internal annotator identifier. Avoid storing personal names in the dataset. |
| `reviewer_id` | Optional | string | Internal reviewer identifier for quality-control review. |
| `annotation_round` | Optional | integer | Annotation pass number, starting at `1`. |
| `label_source` | Yes | enum | Source of labels. Allowed values: `human`, `reviewed_human`, `adjudicated_human`, `imported`, `external_dataset`. |
| `label_notes` | Optional | string | Short explanation for difficult or ambiguous labels. |

### Dataset Management

| Column | Required | Type | Description |
| --- | --- | --- | --- |
| `split` | Yes | enum | Dataset split assignment. Allowed values: `train`, `validation`, `test`, `holdout`, `unassigned`. |
| `created_at` | Yes | datetime | Row creation timestamp in ISO 8601 format. |
| `updated_at` | Optional | datetime | Last update timestamp in ISO 8601 format. |

## Mandatory Columns

The minimum valid ConsultLM dataset row must include:

- `record_id`
- `source_name`
- `source_type`
- `language`
- `consultation_domain`
- `comment_text`
- `contains_personal_data`
- `redaction_status`
- `sentiment_label`
- `sentiment_confidence`
- `topic_primary`
- `recommendation_label`
- `annotation_status`
- `label_source`
- `split`
- `created_at`

## Optional Columns

Optional columns add traceability, quality review, richer labels, or future modeling value:

- `source_id`
- `source_url`
- `collection_date`
- `country`
- `region`
- `consultation_topic`
- `comment_text_clean`
- `text_length_chars`
- `text_length_words`
- `emotion_primary`
- `emotion_secondary`
- `emotion_intensity`
- `topic_secondary`
- `recommendation_target`
- `urgency_label`
- `actionability_label`
- `annotator_id`
- `reviewer_id`
- `annotation_round`
- `label_notes`
- `updated_at`

## Sentiment Label Taxonomy

Use one primary sentiment label per row.

| Label | Meaning | Example Signal |
| --- | --- | --- |
| `positive` | The comment expresses support, satisfaction, approval, or optimism. | "This proposal will improve access." |
| `negative` | The comment expresses criticism, dissatisfaction, opposition, or concern. | "This plan will make the service worse." |
| `neutral` | The comment is factual, procedural, or informational without clear sentiment. | "The consultation closes on Friday." |
| `mixed` | The comment includes meaningful positive and negative sentiment. | "The idea is useful, but the cost is too high." |
| `unclear` | The sentiment cannot be reliably determined from the text. | "It depends on the final details." |

## Emotion Label Taxonomy

Emotion labels are optional because a comment may have sentiment without a clear emotion.

Recommended values:

- `none`
- `approval`
- `gratitude`
- `satisfaction`
- `happiness`
- `hope`
- `trust`
- `concern`
- `frustration`
- `anger`
- `disappointment`
- `fear`
- `confusion`
- `skepticism`
- `sadness`
- `urgency`
- `neutral`

Use `emotion_primary` for the strongest visible emotion. Use `emotion_secondary` only when additional emotions are clearly present.

Use `neutral` when a factual or calm tone should be modeled explicitly. Use `none` when no emotion label should be assigned.

## Topic and Category Taxonomy

Use `topic_primary` for the main issue discussed.

Recommended values:

- `accessibility`
- `affordability`
- `availability`
- `communication`
- `cost`
- `equity`
- `implementation`
- `legal_or_policy`
- `quality`
- `safety`
- `staffing`
- `timeliness`
- `transparency`
- `environmental_impact`
- `community_impact`
- `technical_issue`
- `other`
- `unclear`

For the compact model topic head, broad domain labels are `healthcare`, `education`, `transport`, `public_services`, `government_schemes`, and `general`. Use `general` for comments outside the e-consultation or public-service domain.

Domain-specific topics can be added later, but additions should be documented before use.

## Recommendation Label Taxonomy

Use one primary recommendation label per row.

| Label | Meaning |
| --- | --- |
| `no_recommendation` | The comment does not ask for a change or action. |
| `support_current_plan` | The comment recommends continuing or approving the proposed plan. |
| `oppose_current_plan` | The comment recommends stopping, rejecting, or reversing the proposed plan. |
| `modify_plan` | The comment recommends changing part of the proposal. |
| `request_information` | The comment asks for more detail, evidence, or clarification. |
| `request_service_improvement` | The comment asks for better service delivery or operational improvements. |
| `raise_risk` | The comment warns about a potential harm, risk, or unintended consequence. |
| `other_recommendation` | The comment includes a recommendation that does not fit the listed labels. |
| `unclear` | A possible recommendation is present but cannot be interpreted reliably. |

## Confidence Score

`sentiment_confidence` records the human annotator's confidence in the sentiment label.

Allowed range:

- Minimum: `0.00`
- Maximum: `1.00`

Recommended interpretation:

- `1.00`: Very clear label with little room for disagreement.
- `0.80`: Clear label, but minor ambiguity exists.
- `0.60`: Reasonable label, but another trained annotator might disagree.
- `0.40`: Weak label; should be reviewed.
- `0.20`: Very uncertain; likely needs adjudication.
- `0.00`: No usable confidence; the row should not be used for training.

Rows with confidence below `0.60` should not enter the primary training set without review.

## Example Row

```text
record_id: CLM-000001
source_name: local_consultation_export
source_type: public_consultation
language: en
consultation_domain: transport
consultation_topic: bus_routes
comment_text: The new route is helpful, but the evening schedule is still too limited.
contains_personal_data: false
redaction_status: not_required
sentiment_label: mixed
sentiment_confidence: 0.85
emotion_primary: concern
emotion_secondary: approval
emotion_intensity: medium
topic_primary: availability
recommendation_label: modify_plan
recommendation_target: service_improvement
urgency_label: medium
actionability_label: actionable
annotation_status: reviewed
label_source: reviewed_human
split: train
created_at: 2026-07-01T00:00:00Z
```

## Phase 4 Sample Dataset

Phase 4 introduces a compact sample dataset for consultation comment collection only:

```text
ai/data/raw/consultation_comments_sample_100.csv
```

This sample contains 100 realistic consultation comments using the requested Phase 4 columns:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

The compact columns map to the broader canonical dataset design as follows:

| Phase 4 column | Canonical equivalent |
| --- | --- |
| `id` | `record_id` |
| `comment` | `comment_text` |
| `sentiment` | `sentiment_label` |
| `emotion` | `emotion_primary` |
| `topic` | `consultation_domain` or `topic_primary`, depending on future normalization |
| `recommendation` | `recommendation_label` |
| `confidence_score` | `sentiment_confidence` |

The original sample covers healthcare, education, transport, public services, and government schemes, and includes Positive, Negative, Neutral, and Mixed sentiment examples. Later compact training samples add `general` topic examples and explicit `neutral` emotion examples for out-of-domain and factual comments. These samples are not canonical training datasets yet and should be normalized against the full schema before future production model development.
