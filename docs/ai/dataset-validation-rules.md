# Dataset Validation Rules

These rules define whether a ConsultLM dataset row is structurally valid and suitable for future model training.

This document is documentation only. Phase 5 defines preprocessing validation design but does not add tokenizer, model, training, inference, API, frontend, or Supabase implementation.

## File-Level Rules

- Dataset files must use UTF-8 encoding.
- Canonical column names must match [Dataset Design](dataset-design.md).
- Required columns must be present.
- Extra columns are allowed only when documented.
- Dates must use ISO formats.
- Boolean values must use `true` or `false`.
- Empty strings should represent missing optional values.

## Phase 4 Sample Column Rules

The Phase 4 compact sample dataset uses:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

These column rules apply to `ai/data/raw/consultation_comments_sample_100.csv` and any future compact sample derived from it.

| Column | Required | Type | Allowed values or rule |
| --- | --- | --- | --- |
| `id` | Yes | string | Must be non-empty, unique, stable, and preferably match `CLM-SAMPLE-###` for the current sample. |
| `comment` | Yes | string | Must be non-empty after trimming and at least 3 visible characters. Comments under 3 words should be reviewed. |
| `sentiment` | Yes | enum | Must be one of `Positive`, `Negative`, `Neutral`, `Mixed`. |
| `emotion` | Yes | enum | Must be one of the approved emotion labels listed below. Use `none` when no emotion is visible. |
| `topic` | Yes | enum | Must be one of `healthcare`, `education`, `transport`, `public_services`, `government_schemes`, or `general` for compact model-training samples. |
| `recommendation` | Yes | enum | Must be one of the approved recommendation labels listed below. |
| `confidence_score` | Yes | decimal | Must parse as a number from `0.00` to `1.00`. Values below `0.60` require review before future training use. |

Approved compact emotion labels:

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

Approved compact recommendation labels:

- `no_recommendation`
- `support_current_plan`
- `oppose_current_plan`
- `modify_plan`
- `request_information`
- `request_service_improvement`
- `raise_risk`
- `other_recommendation`
- `unclear`

## Cleaning Validation Rules

- Leading and trailing whitespace must be removed from all compact text fields.
- Repeated internal whitespace in `comment` should be normalized to a single space unless line breaks are intentionally preserved by a future schema.
- Unicode text should be normalized to NFC.
- Non-breaking spaces, repeated tabs, and zero-width spaces should be normalized or removed when they do not carry meaning.
- Unprintable control characters should be removed or flagged.
- Special characters that affect meaning, such as punctuation, currency symbols, percentages, and numbers, should be preserved.
- Empty comments after normalization are invalid.
- Duplicate `id` values are invalid.
- Duplicate `comment` values should be flagged for review rather than automatically removed.
- Invalid labels should be flagged and not guessed.

## Required Field Rules

The following fields must not be empty:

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

## Identifier Rules

- `record_id` must be unique across the dataset.
- `record_id` should be stable across exports.
- `source_id` may repeat only if the source itself contains duplicates.
- Duplicate `comment_text` values should be flagged for review rather than automatically removed.

## Text Rules

- `comment_text` must contain at least 3 non-whitespace characters.
- `comment_text` should not contain unresolved redaction markers unless documented.
- `comment_text` should not contain direct personal identifiers after privacy review.
- Extremely long comments should be flagged for review, not automatically deleted.

Recommended length flags:

- Under 3 words: review for usefulness.
- Over 1,000 words: review for segmentation or outlier handling.

## Label Rules

- `sentiment_label` must be one of the approved sentiment labels.
- `sentiment_confidence` must be between `0.00` and `1.00`.
- `topic_primary` must be one of the approved topic labels.
- `recommendation_label` must be one of the approved recommendation labels.
- `emotion_primary` must be blank or one of the approved emotion labels.
- `emotion_intensity` must be blank or one of `none`, `low`, `medium`, `high`.

## Privacy Rules

- Rows with `redaction_status` set to `needs_review` must not be used for training.
- Rows with `redaction_status` set to `rejected_sensitive` must not be used for training.
- Rows with `contains_personal_data` set to `true` require review before training use.
- Label notes must not introduce personal data removed from the comment.

## Training Eligibility Rules

A row is eligible for the primary training dataset only when:

- `annotation_status` is `reviewed` or `adjudicated`.
- `label_source` is `reviewed_human` or `adjudicated_human`.
- `sentiment_confidence` is at least `0.60`.
- `redaction_status` is `not_required` or `redacted`.
- `split` is one of `train`, `validation`, or `test`.

Rows that fail these rules may still be useful for review, analysis, or future weak supervision experiments, but they should not silently enter the main training data.
