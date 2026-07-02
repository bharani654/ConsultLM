# Data Quality Checklist

Use this checklist before promoting any consultation dataset from `ai/data/raw/` or `ai/data/interim/` into `ai/data/processed/`.

## File Checks

- [ ] Dataset file uses UTF-8 encoding.
- [ ] Dataset is parseable as CSV.
- [ ] Header row is present.
- [ ] Required columns are present.
- [ ] Column names match documented schema exactly.
- [ ] Row count is recorded.
- [ ] Source file path is recorded.

## Column Checks

- [ ] `id` values are present.
- [ ] `id` values are unique.
- [ ] `comment` values are present.
- [ ] `comment` values are not empty after trimming.
- [ ] `sentiment` values use the approved label set.
- [ ] `emotion` values use the approved label set.
- [ ] `topic` values use the approved label set.
- [ ] `recommendation` values use the approved label set.
- [ ] `confidence_score` values are numeric.
- [ ] `confidence_score` values are between `0.00` and `1.00`.

## Cleaning Checks

- [ ] Leading and trailing whitespace has been removed from text fields.
- [ ] Repeated whitespace has been normalized.
- [ ] Unicode has been normalized to the documented form.
- [ ] Unsupported control characters have been removed or flagged.
- [ ] Special characters with policy meaning have been preserved.
- [ ] Empty comments have been rejected or sent for review.
- [ ] Duplicate identifiers have been rejected or sent for correction.
- [ ] Duplicate comments have been flagged for review.

## Label and Distribution Checks

- [ ] Positive sentiment examples are present.
- [ ] Negative sentiment examples are present.
- [ ] Neutral sentiment examples are present.
- [ ] Mixed sentiment examples are present.
- [ ] Healthcare comments are present.
- [ ] Education comments are present.
- [ ] Transport comments are present.
- [ ] Public services comments are present.
- [ ] Government schemes comments are present.
- [ ] Any class imbalance is documented.

## Review Checks

- [ ] Rows with invalid labels are listed in a review artifact.
- [ ] Rows with missing required values are listed in a review artifact.
- [ ] Rows with low confidence scores are listed in a review artifact.
- [ ] Rows with possible personal data are listed in a review artifact.
- [ ] Reviewer decisions are documented before processed output is created.

## Storage Checks

- [ ] Raw input file remains unchanged.
- [ ] Interim review files are stored in `ai/data/interim/`.
- [ ] Approved cleaned files are stored in `ai/data/processed/`.
- [ ] Cleaning report is stored with the output or in `ai/data/interim/`.
- [ ] Output filename includes enough context to identify the source dataset.
- [ ] Known limitations are documented.

## Out-of-Scope Checks

- [ ] No tokenizer has been added.
- [ ] No AI model has been added.
- [ ] No training code has been added.
- [ ] No inference code has been added.
- [ ] No FastAPI implementation has been added.
- [ ] No React implementation has been added.
- [ ] No Supabase integration has been added.
