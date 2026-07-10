# Preprocessing Workflow

This document defines the complete ConsultLM preprocessing workflow for Phase 5.

Phase 5 is limited to dataset preprocessing design and validation. It does not create a tokenizer, transformer, training process, inference process, FastAPI service, React app, or Supabase integration.

## Inputs

Current Phase 4 sample input:

```text
ai/data/raw/consultation_comments_sample_100.csv
```

Expected compact columns:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

## Pipeline Overview

1. Ingest raw CSV.
2. Check file-level requirements.
3. Validate required columns and column order.
4. Validate each row identifier.
5. Clean and normalize comment text.
6. Validate labels and confidence scores.
7. Detect duplicates and empty comments.
8. Separate accepted rows from review rows.
9. Store interim review artifacts.
10. Store approved cleaned output.
11. Record a data quality checklist result.

## Step 1: Ingest Raw CSV

The raw CSV should be read using UTF-8 encoding. The loader should preserve quoted text and should not alter values during ingestion.

Acceptance criteria:

- File exists in `ai/data/raw/`.
- File extension is `.csv`.
- File can be parsed as a table.
- Header row is present.
- Row count is greater than zero.

## Step 2: File-Level Validation

Validate that the dataset has the expected compact schema:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

The Phase 4 sample should not contain additional columns unless documentation is updated first.

## Step 3: Missing Value Checks

Required columns for the Phase 4 sample:

- `id`
- `comment`
- `sentiment`
- `emotion`
- `topic`
- `recommendation`
- `confidence_score`

Rows with missing required values should be placed in an interim review file. Missing comments must not be filled or inferred.

## Step 4: Text Cleaning

Apply conservative text cleanup:

- Trim leading and trailing whitespace.
- Normalize Unicode to NFC.
- Normalize line endings.
- Replace tabs, non-breaking spaces, and repeated whitespace with single spaces.
- Remove unprintable control characters.
- Preserve punctuation, numbers, casing, negation, and sentiment-bearing wording.

Do not apply stemming, lemmatization, stop-word removal, translation, lowercasing, or spelling correction in Phase 5.

## Step 5: Empty Comment Handling

After whitespace and Unicode normalization:

- Reject comments with zero visible characters.
- Flag comments under 3 words for review.
- Keep the original row identifier in review outputs.

## Step 6: Duplicate Detection

Duplicate checks:

- `id` must be unique.
- Exact duplicate `comment` values should be flagged.
- Near duplicates are documented as a future enhancement and should not be handled automatically in Phase 5.

Duplicate comments are not automatically deleted because repeated public comments may represent valid participation patterns.

## Step 7: Label Validation

Allowed compact sentiment labels:

- `Positive`
- `Negative`
- `Neutral`
- `Mixed`

Allowed compact emotions:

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

Allowed compact topics:

- `healthcare`
- `education`
- `transport`
- `public_services`
- `government_schemes`

Allowed compact recommendations:

- `no_recommendation`
- `support_current_plan`
- `oppose_current_plan`
- `modify_plan`
- `request_information`
- `request_service_improvement`
- `raise_risk`
- `other_recommendation`
- `unclear`

Invalid labels should be flagged for review. Automatic correction is limited to documented whitespace and casing normalization.

## Step 8: Confidence Score Validation

`confidence_score` must be a decimal number between `0.00` and `1.00`.

Rules:

- Reject non-numeric values.
- Reject values below `0.00`.
- Reject values above `1.00`.
- Flag values below `0.60` for review before future training eligibility.

## Step 9: Interim Outputs

Interim outputs should be reproducible and review-friendly.

Suggested future files:

```text
ai/data/interim/consultation_comments_sample_100_cleaning_report.csv
ai/data/interim/consultation_comments_sample_100_review_rows.csv
```

The cleaning report should include row counts, invalid field counts, duplicate counts, empty comment counts, and label distribution summaries.

## Step 10: Processed Outputs

Only rows that pass validation should be written to `ai/data/processed/`.

Suggested future file:

```text
ai/data/processed/consultation_comments_sample_100_clean.csv
```

The processed file should keep the Phase 4 compact schema unless a future phase explicitly normalizes it into the full canonical dataset schema.

## Step 11: Audit Metadata

Each preprocessing run should record:

- Input file path.
- Output file path.
- Dataset version or date.
- Cleaning rule document version.
- Total rows read.
- Total rows accepted.
- Total rows sent to review.
- Known limitations.
- Reviewer or process owner.

## Out of Scope

The following are explicitly out of scope for Phase 5:

- Tokenizer implementation.
- Transformer or model implementation.
- Model training.
- Model inference.
- FastAPI routes.
- React UI.
- Supabase tables, storage, functions, or integration.
