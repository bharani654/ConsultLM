# Tokenizer Design

This document defines the planned tokenizer approach for ConsultLM.

Phase 6 is documentation and planning only. It does not implement tokenizer code, model code, training, inference, FastAPI, React, or Supabase integration.

## Tokenization Goal

ConsultLM will analyze public consultation comments for sentiment, emotion, topic, and recommendation signals. The tokenizer should convert cleaned consultation text into stable token IDs while preserving policy-relevant wording such as negation, service names, scheme names, numbers, and punctuation that affects meaning.

The tokenizer should be designed for:

- Short and medium-length consultation comments.
- English text in the initial dataset.
- Domain terms from healthcare, education, transport, public services, and government schemes.
- Future expansion to larger datasets without changing the core data contract.

## Tokenization Options

### Word-Level Tokenization

Word-level tokenization splits text into whole words and punctuation units.

Example:

```text
The bus service is not reliable.
```

Possible tokens:

```text
The | bus | service | is | not | reliable | .
```

Benefits:

- Easy to understand and inspect.
- Preserves familiar word boundaries.
- Works reasonably well for small, clean vocabularies.

Limitations:

- Large vocabulary size when comments include names, locations, spelling variants, scheme names, or rare terms.
- Unknown words become frequent unless the vocabulary is very large.
- Poor handling of misspellings and new policy terms.

### Character-Level Tokenization

Character-level tokenization splits text into individual characters.

Example:

```text
bus
```

Possible tokens:

```text
b | u | s
```

Benefits:

- Very small vocabulary.
- Can represent any word, spelling variant, or rare term.
- Avoids unknown words for most visible characters.

Limitations:

- Produces long sequences.
- Makes it harder for future models to learn word-level meaning efficiently.
- Less interpretable for dataset review.

### Subword Tokenization

Subword tokenization splits text into common words and reusable word pieces. Frequent words may remain whole, while rare words are broken into smaller units.

Example:

```text
unreliable transport
```

Possible tokens:

```text
un | reliable | transport
```

or:

```text
unre | liable | transport
```

depending on the subword algorithm and learned vocabulary.

Benefits:

- Handles rare words better than word-level tokenization.
- Produces shorter sequences than character-level tokenization.
- Supports new scheme names, locations, and spelling variants without mapping every rare word to `<UNK>`.
- Keeps vocabulary size manageable.

Limitations:

- Less immediately readable than word-level tokens.
- Requires a documented vocabulary training process in a future phase.
- Token boundaries may be unintuitive without tooling.

## Recommended Tokenizer Type

ConsultLM should use a subword tokenizer in a future implementation phase.

Recommended family:

```text
Byte Pair Encoding (BPE) or WordPiece-style subword tokenization
```

Reasoning:

- Consultation comments contain domain-specific terms that may change over time.
- Government scheme names, service names, place references, and spelling variations can create many rare words.
- A pure word-level tokenizer would produce too many unknown tokens on new consultation data.
- A pure character-level tokenizer would make sequences longer than necessary.
- Subword tokenization provides the best balance of vocabulary size, coverage, and sequence efficiency.

No specific library is selected in Phase 6. Library choice belongs to a future implementation phase.

## Special Tokens

The tokenizer vocabulary must reserve these special tokens:

| Token | Purpose |
| --- | --- |
| `<PAD>` | Padding token used to make shorter sequences match the fixed maximum sequence length. |
| `<UNK>` | Unknown token used when a token or character sequence cannot be represented by the vocabulary. |
| `<BOS>` | Beginning-of-sequence token placed before the first content token. |
| `<EOS>` | End-of-sequence token placed after the final content token. |

Recommended reserved IDs:

| Token | ID |
| --- | ---: |
| `<PAD>` | 0 |
| `<UNK>` | 1 |
| `<BOS>` | 2 |
| `<EOS>` | 3 |

The reserved IDs should remain stable across tokenizer versions unless a future migration is explicitly documented.

## Vocabulary Creation Rules

Vocabulary creation should happen only after the cleaned dataset is available in `ai/data/processed/`.

Future vocabulary creation rules:

1. Use only validated cleaned comment text.
2. Train vocabulary on training data only after dataset splitting is finalized, to avoid leaking validation or test text into vocabulary construction.
3. Preserve `<PAD>`, `<UNK>`, `<BOS>`, and `<EOS>` as the first four vocabulary entries.
4. Normalize text according to the Phase 5 preprocessing workflow before vocabulary creation.
5. Preserve negation words such as `not`, `no`, `never`, and `without`.
6. Preserve numbers, percentages, currency symbols, and punctuation when they carry policy meaning.
7. Do not remove stop words during tokenizer vocabulary creation.
8. Do not lowercase text unless a future documented experiment shows it improves quality without losing important meaning.
9. Exclude rows that fail validation or require privacy review.
10. Record tokenizer version, dataset version, vocabulary size, maximum sequence length, and preprocessing rules used.

Recommended initial vocabulary size for future experiments:

```text
8,000 to 16,000 subword tokens
```

This range is small enough for an early local model experiment while still giving better coverage than a tiny word vocabulary.

## Token-to-ID Mapping

The tokenizer must maintain a stable token-to-ID mapping.

Example:

```text
<PAD> -> 0
<UNK> -> 1
<BOS> -> 2
<EOS> -> 3
clinic -> 104
service -> 217
un -> 392
reliable -> 845
```

Tokenization output for a future model should be a list of integer IDs.

Example text:

```text
The clinic service is reliable.
```

Possible token sequence:

```text
<BOS> | The | clinic | service | is | reliable | . | <EOS>
```

Possible ID sequence:

```text
2, 58, 104, 217, 76, 845, 19, 3
```

Unknown or unsupported token pieces should map to `<UNK>`:

```text
unknown_piece -> 1
```

## ID-to-Token Mapping

The tokenizer must also support reverse lookup from ID to token.

Example:

```text
0 -> <PAD>
1 -> <UNK>
2 -> <BOS>
3 -> <EOS>
104 -> clinic
217 -> service
```

The reverse mapping is needed for debugging, auditability, dataset inspection, and future model explainability work.

Every token ID in encoded data must have exactly one corresponding token in the vocabulary file.

## Maximum Sequence Length

Recommended initial maximum sequence length:

```text
128 tokens
```

Reasoning:

- The current sample comments are short consultation-style comments.
- `128` tokens should cover most concise public feedback while keeping future local experiments efficient.
- Longer comments can be truncated or handled with a documented segmentation strategy in a future phase.

Future validation should calculate comment token length distribution on the cleaned dataset before finalizing this value.

Handling rules:

- Add `<BOS>` at the beginning of each sequence.
- Add `<EOS>` after the final content token.
- Pad shorter sequences with `<PAD>` until they reach the maximum length.
- If a sequence is longer than the maximum length, truncate only according to a documented policy.
- Truncation should preserve the most sentiment-bearing text when possible, but no truncation strategy is implemented in Phase 6.

## Planned Tokenizer Artifacts

Future tokenizer implementation may create artifacts such as:

```text
ai/tokenizer/vocab.json
ai/tokenizer/tokenizer_config.json
ai/tokenizer/tokenizer_version.md
```

Phase 8 creates the initial tokenizer vocabulary artifacts in `ai/tokenizer/` according to this plan. See [Tokenizer Implementation](tokenizer-implementation.md) for the implemented module and artifact details.

## Versioning Rules

Future tokenizer versions should record:

- Tokenizer type.
- Vocabulary size.
- Special tokens and reserved IDs.
- Maximum sequence length.
- Dataset version used to create the vocabulary.
- Preprocessing workflow version.
- Date created.
- Known limitations.

Changing any of these should produce a new tokenizer version.

## Out of Scope

The following are explicitly out of scope for Phase 6:

- Tokenizer code.
- Vocabulary training scripts.
- Encoded dataset generation.
- Transformer or model implementation.
- Model training.
- Model inference.
- FastAPI routes.
- React UI.
- Supabase integration.
