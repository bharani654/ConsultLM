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
- Convert unusual quotation marks only if meaning is preserved.
- Preserve punctuation that affects sentiment.

Avoid these changes unless explicitly studied:

- Lowercasing everything.
- Removing stop words.
- Removing negations.
- Removing punctuation.
- Correcting spelling automatically.
- Translating comments automatically.

## Duplicates

Duplicates should be reviewed before removal.

Types of duplicates:

- Exact duplicate text.
- Same response submitted multiple times.
- Boilerplate campaign responses.
- Near duplicates with small edits.

Duplicates may be useful because repeated public comments can represent public participation patterns. The decision to deduplicate should depend on the modeling goal.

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
