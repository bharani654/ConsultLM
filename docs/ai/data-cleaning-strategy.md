# Data Cleaning Strategy

Data cleaning for ConsultLM should protect privacy while preserving the meaning of consultation comments.

Cleaning should be documented and reversible where possible.

## Core Principles

- Preserve the original reviewed comment in `comment_text`.
- Store cleaned text separately in `comment_text_clean`.
- Do not silently change sentiment-bearing words.
- Do not remove criticism, emotion, spelling variation, or informal language just because it is messy.
- Remove or redact personal data before training.
- Record cleaning assumptions in documentation.

## Phase 5 Cleaning Pipeline

The Phase 5 pipeline is a documented preprocessing design only. It does not implement tokenization, model training, inference, APIs, frontend code, or database integration.

Recommended pipeline stages:

1. Load the source CSV from `ai/data/raw/`.
2. Validate the file structure, required columns, encoding, and row identifiers.
3. Normalize text fields without changing sentiment meaning.
4. Detect missing values, empty comments, duplicate records, and invalid labels.
5. Produce a cleaning report for rows that need review.
6. Write review-ready intermediate outputs to `ai/data/interim/`.
7. Write approved cleaned datasets to `ai/data/processed/`.
8. Record the input file, output file, cleaning date, rule version, and known limitations.

No raw row should be overwritten. Raw files remain immutable inputs.

## Phase 4 Compact Sample Columns

The Phase 4 sample dataset uses this compact schema:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

Cleaning decisions for this compact schema:

| Column | Cleaning rule |
| --- | --- |
| `id` | Trim whitespace. Preserve original casing. Flag missing, duplicated, or non-stable identifiers. |
| `comment` | Normalize Unicode, line endings, and repeated whitespace. Preserve punctuation and sentiment-bearing wording. Flag empty or near-empty comments. |
| `sentiment` | Trim whitespace and normalize known case variants only after validation. Flag values outside the approved label set. |
| `emotion` | Trim whitespace and normalize known case variants only after validation. Flag values outside the approved label set. |
| `topic` | Trim whitespace and normalize known case variants only after validation. Flag values outside the approved topic set. |
| `recommendation` | Trim whitespace and normalize known case variants only after validation. Flag values outside the approved recommendation set. |
| `confidence_score` | Trim whitespace, parse as decimal, and flag values outside `0.00` to `1.00`. |

## Missing Values

Missing values should be handled by column role:

- Required identifiers, comments, labels, topics, recommendations, and confidence scores must be flagged for correction.
- Missing optional values in future canonical datasets should remain empty strings unless the schema defines a default.
- Missing `emotion` may be set to `none` only when the comment is factual and no emotion is visible.
- Missing `comment` values must not be imputed.

Rows with missing required values should move to review output, not to the approved cleaned dataset.

## Empty Comments

An empty comment is a row where `comment` or `comment_text` is blank after trimming whitespace and line breaks.

Handling rules:

- Flag blank comments as invalid for modeling.
- Flag comments under 3 words for human review.
- Do not invent or fill comment text.
- Preserve the original row in a rejected or review report for auditability.

## Privacy Cleaning

Potential personal data should be removed or replaced before training.

Examples:

- Names.
- Email addresses.
- Phone numbers.
- Postal addresses.
- Account numbers.
- Case numbers.
- Exact dates of birth.
- Any unique identifier that could expose a respondent.

Recommended replacement style:

- `[NAME]`
- `[EMAIL]`
- `[PHONE]`
- `[ADDRESS]`
- `[ID]`
- `[DATE_OF_BIRTH]`

## Text Normalization

Allowed normalization for future modeling:

- Trim leading and trailing whitespace.
- Normalize repeated spaces.
- Normalize line endings.
- Normalize Unicode to a documented canonical form, preferably NFC for stored text.
- Replace non-breaking spaces and invisible spacing characters with normal spaces when they do not carry meaning.
- Convert unusual quotation marks only if meaning is preserved.
- Preserve punctuation that affects sentiment.

Avoid these changes unless explicitly studied:

- Lowercasing everything.
- Removing stop words.
- Removing negations.
- Removing punctuation.
- Correcting spelling automatically.
- Translating comments automatically.

## Unicode Normalization

Unicode normalization should make equivalent text representations consistent while preserving readable content.

Recommended rules:

- Store cleaned comments using Unicode NFC normalization.
- Preserve non-English names, places, and words unless privacy review requires redaction.
- Replace zero-width spaces, repeated tabs, and non-breaking spaces with normal spaces.
- Flag control characters that are not normal line breaks or tabs.
- Do not strip accents or transliterate text unless a future documented experiment requires it.

## Special Characters

Special characters should be handled conservatively.

Allowed cleanup:

- Remove or replace unprintable control characters.
- Normalize repeated decorative punctuation only when it is clearly accidental and documented.
- Preserve punctuation that affects tone, negation, urgency, or quoted speech.
- Preserve currency symbols, percentages, and numbers when they carry policy meaning.

Characters that may indicate file corruption or unsafe content should be flagged for review instead of silently removed.

## Duplicates

Duplicates should be reviewed before removal.

Types of duplicates:

- Exact duplicate text.
- Same response submitted multiple times.
- Boilerplate campaign responses.
- Near duplicates with small edits.

Duplicates may be useful because repeated public comments can represent public participation patterns. The decision to deduplicate should depend on the modeling goal.

Phase 5 duplicate handling:

- Exact duplicate `id` values are invalid and must be corrected before cleaned output.
- Exact duplicate comment text should be flagged as `duplicate_comment_exact`.
- Near duplicate comment text should be flagged for later manual review if tooling is added in a future phase.
- Campaign-style duplicates should not be deleted automatically.

## Invalid Labels

Invalid labels are values outside the approved taxonomy for their column.

Handling rules:

- Flag invalid labels with the column name and observed value.
- Do not guess a replacement label automatically.
- Allow only documented mapping of casing or whitespace variants, such as ` positive ` to `Positive` in the compact sample.
- Send rows with unresolved invalid labels to interim review output.

## Sensitive and Harmful Content

Some comments may contain abusive, discriminatory, or harmful language.

Handling rules:

- Keep only if necessary for the domain task and legally permissible.
- Redact personal data first.
- Flag content for reviewer awareness.
- Do not expose sensitive content in examples unless necessary.

## Cleaning Audit Trail

For future phases, each cleaning process should record:

- Input dataset version.
- Output dataset version.
- Cleaning rules used.
- Date of cleaning.
- Reviewer or process owner.
- Known limitations.

## Storage of Cleaned Data

Cleaned data should be stored separately from raw data:

- `ai/data/raw/`: immutable source CSV files and small approved samples.
- `ai/data/interim/`: review files, cleaning reports, rejected-row reports, and partially cleaned outputs.
- `ai/data/processed/`: approved cleaned datasets that passed validation and are ready for future splitting or modeling work.

Suggested Phase 5 output names for future scripts:

- `ai/data/interim/consultation_comments_sample_100_cleaning_report.csv`
- `ai/data/interim/consultation_comments_sample_100_review_rows.csv`
- `ai/data/processed/consultation_comments_sample_100_clean.csv`

Processed outputs should include the same row identifier as the raw input and should never overwrite raw files.
