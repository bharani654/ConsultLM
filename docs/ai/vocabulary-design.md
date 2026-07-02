# Vocabulary Design

This document defines the planned vocabulary creation strategy for ConsultLM.

Phase 7 is documentation and planning only. It does not implement tokenizer code, vocabulary generation code, model code, training, inference, FastAPI, React, or Supabase integration.

## Vocabulary Goal

The ConsultLM vocabulary will define the allowed token inventory for future text encoding. It should support public consultation comments across healthcare, education, transport, public services, and government schemes while preserving sentiment-bearing wording and domain-specific policy language.

The vocabulary must be:

- Stable enough for reproducible experiments.
- Small enough for local-first development.
- Flexible enough to represent rare scheme names, service names, spelling variants, and new policy terms.
- Auditable through explicit token-to-ID and ID-to-token files.

## Tokenizer Relationship

The Phase 6 tokenizer design recommends a future subword tokenizer using a BPE or WordPiece-style approach.

The vocabulary design follows that recommendation:

- Frequent whole words may become complete tokens.
- Common word fragments may become subword tokens.
- Rare terms should be representable as combinations of subword tokens where possible.
- Truly unsupported pieces should map to `<UNK>`.

No vocabulary should be generated until a future implementation phase.

## Vocabulary Size Planning

Recommended initial vocabulary size:

```text
8,000 to 16,000 tokens
```

Planning tiers:

| Tier | Vocabulary size | Intended use |
| --- | ---: | --- |
| Small pilot | 4,000 to 8,000 | Quick experiments on the sample dataset or a small expanded dataset. |
| Initial project target | 8,000 to 16,000 | Recommended first serious ConsultLM vocabulary. |
| Expanded corpus | 16,000 to 32,000 | Future use if the dataset grows across more domains, regions, or languages. |

The first production candidate should start near the lower end of the initial target and expand only if unknown-token rates or excessive token fragmentation become problematic.

## Token Selection Source

Tokens should be selected from validated cleaned consultation text only.

Eligible source text:

- Cleaned comments in `ai/data/processed/`.
- Rows that passed Phase 5 validation.
- Rows approved for future training use.
- Training split only, once dataset splitting exists.

Excluded source text:

- Raw comments that have not passed cleaning.
- Rows with empty comments.
- Rows with invalid labels.
- Rows requiring privacy review.
- Validation, test, or holdout rows after dataset splitting is finalized.
- Documentation text, labels, IDs, metadata fields, and comments from code or README files.

Using training text only prevents vocabulary construction from leaking information from validation or test data.

## Token Selection Rules

Future vocabulary creation should follow these rules:

1. Start with reserved special tokens.
2. Apply the documented Phase 5 text normalization rules.
3. Learn candidate subword tokens from cleaned comment text.
4. Rank candidate tokens by frequency and usefulness for representing the corpus.
5. Preserve tokens that reduce unknown-token usage and excessive fragmentation.
6. Keep punctuation, numbers, percentages, and currency symbols when they carry policy meaning.
7. Preserve negation tokens such as `not`, `no`, `never`, and `without`.
8. Do not remove stop words.
9. Do not lowercase text unless a future documented experiment approves it.
10. Exclude personal data placeholders only if a future privacy review decides they should not appear in model input.

Domain terms such as health center, scholarship, bus pass, service counter, and pension scheme should be representable either as whole tokens or reliable subword combinations.

## Frequency Threshold Rules

Frequency thresholds should be chosen after the cleaned dataset size is known.

Recommended initial rules:

| Rule | Recommendation |
| --- | --- |
| Minimum frequency for whole-word candidates | At least `2` occurrences in the training corpus for pilot data; increase to `5` or more for larger data. |
| Minimum frequency for subword candidates | Determined by the future subword algorithm, but low-value singletons should not be promoted unless needed for coverage. |
| Rare words | Represent through subword pieces where possible. |
| Single-occurrence spelling variants | Avoid adding as whole tokens unless they are important domain terms. |
| Numbers | Prefer reusable number or digit handling rather than adding every unique number as a whole token. |
| Punctuation | Include punctuation tokens only when they appear in meaningful contexts or are required by the tokenizer algorithm. |

Thresholds should be documented in the vocabulary version metadata.

## Special Tokens

The vocabulary must always include these special tokens as reserved entries:

| Token | Reserved ID | Purpose |
| --- | ---: | --- |
| `<PAD>` | 0 | Pads shorter sequences to the configured maximum sequence length. |
| `<UNK>` | 1 | Represents unknown or unsupported token pieces. |
| `<BOS>` | 2 | Marks the beginning of a sequence. |
| `<EOS>` | 3 | Marks the end of a sequence. |

Rules:

- Special tokens must appear before learned vocabulary tokens.
- Special token IDs must remain stable across versions unless a documented migration is created.
- Special tokens must not be learned from dataset text.
- If the literal strings `<PAD>`, `<UNK>`, `<BOS>`, or `<EOS>` appear in a comment, they should be escaped or handled by tokenizer rules in a future implementation phase.

## Unknown Word Handling

Unknown handling should minimize information loss.

Preferred behavior for future subword tokenization:

1. Try to represent an unfamiliar word using known subword pieces.
2. If the word cannot be decomposed into known pieces, map the unsupported piece to `<UNK>`.
3. Track unknown-token rate during validation.
4. Review examples with high unknown-token usage before accepting a vocabulary version.

Unknown-token monitoring:

- Overall `<UNK>` rate should be reported for the dataset.
- `<UNK>` rate should be checked by topic/domain.
- Rows with unusually high `<UNK>` usage should be reviewed for encoding issues, language mismatch, privacy artifacts, or corrupted text.

High unknown-token rates may indicate that the vocabulary is too small, the tokenizer was trained on the wrong source, or preprocessing changed between vocabulary creation and encoding.

## Vocabulary Artifact Format

Future vocabulary artifacts should be stored in a dedicated tokenizer or vocabulary artifact folder, not in `docs/ai`.

Suggested future location:

```text
ai/tokenizer/
```

Suggested artifact files:

```text
vocab.json
id_to_token.json
vocabulary_metadata.json
vocabulary_version.md
```

Phase 8 creates the initial vocabulary artifacts in `ai/tokenizer/`. See [Tokenizer Implementation](tokenizer-implementation.md) for the implemented module and generated files.

### `vocab.json`

Token-to-ID mapping.

Example format:

```json
{
  "<PAD>": 0,
  "<UNK>": 1,
  "<BOS>": 2,
  "<EOS>": 3,
  "clinic": 104,
  "service": 217
}
```

### `id_to_token.json`

ID-to-token mapping.

Example format:

```json
{
  "0": "<PAD>",
  "1": "<UNK>",
  "2": "<BOS>",
  "3": "<EOS>",
  "104": "clinic",
  "217": "service"
}
```

### `vocabulary_metadata.json`

Machine-readable metadata for reproducibility.

Recommended fields:

```json
{
  "vocabulary_version": "vocab-0.1.0",
  "tokenizer_type": "subword_bpe_or_wordpiece",
  "vocabulary_size": 12000,
  "special_tokens": {
    "<PAD>": 0,
    "<UNK>": 1,
    "<BOS>": 2,
    "<EOS>": 3
  },
  "max_sequence_length": 128,
  "dataset_version": "to_be_defined",
  "preprocessing_workflow": "phase-5",
  "created_at": "to_be_defined",
  "frequency_thresholds": {
    "whole_word_min_frequency": 2,
    "subword_min_frequency": "algorithm_defined"
  }
}
```

### `vocabulary_version.md`

Human-readable summary of the vocabulary version, source dataset, known limitations, review notes, and approval status.

## Versioning Rules

Vocabulary files should use semantic-style versioning:

```text
vocab-MAJOR.MINOR.PATCH
```

Version increments:

| Change | Version impact |
| --- | --- |
| Special token IDs change | Major version |
| Tokenizer type changes | Major version |
| Vocabulary is rebuilt from a different dataset version | Minor version |
| Vocabulary size changes | Minor version |
| Frequency thresholds change | Minor version |
| Metadata typo or documentation correction only | Patch version |

Every vocabulary version should record:

- Vocabulary version.
- Tokenizer type.
- Dataset version.
- Preprocessing workflow version.
- Vocabulary size.
- Special tokens and IDs.
- Frequency thresholds.
- Maximum sequence length.
- Date created.
- Approval or review status.
- Known limitations.

Older vocabulary versions should not be overwritten. They should remain available for reproducing future experiments.

## Quality Checks Before Approval

Before a future vocabulary is accepted:

- Confirm all special tokens are present with reserved IDs.
- Confirm token IDs are unique.
- Confirm every token maps to exactly one ID.
- Confirm every ID maps back to exactly one token.
- Confirm vocabulary size matches metadata.
- Measure unknown-token rate.
- Review high-fragmentation examples.
- Confirm vocabulary was built only from eligible cleaned training text.
- Confirm no private or sensitive raw personal data is embedded as a token.

## Out of Scope

The following are explicitly out of scope for Phase 7:

- Tokenizer implementation.
- Vocabulary generation scripts.
- Encoded dataset generation.
- Model implementation.
- Model training.
- Model inference.
- FastAPI routes.
- React UI.
- Supabase integration.
