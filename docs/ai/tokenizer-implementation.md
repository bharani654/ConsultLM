# Tokenizer Implementation

This document describes the Phase 8 tokenizer and vocabulary implementation.

Phase 8 implements only tokenizer and vocabulary generation behavior. It does not add model code, training code, inference code, FastAPI, React, or Supabase integration.

## Implemented Module

Tokenizer code lives in:

```text
ai/src/consultlm_ai/tokenizer.py
```

The module provides:

- CSV comment loading from a compact training dataset.
- Conservative text normalization.
- BPE-style subword vocabulary creation.
- Special token insertion.
- Vocabulary artifact writing.
- `encode(text)` for text-to-ID conversion.
- `decode(token_ids)` for ID-to-text conversion.

## Source Dataset

The current vocabulary artifacts were regenerated from:

```text
ai/data/raw/consultation_comments_with_general_396.csv
```

The `comment` column is used as the vocabulary source.

## Generated Artifacts

Vocabulary artifacts are stored in:

```text
ai/tokenizer/
```

Generated files:

```text
vocab.json
id_to_token.json
vocabulary_metadata.json
```

## Special Tokens

The implementation reserves the approved special tokens:

| Token | ID |
| --- | ---: |
| `<PAD>` | 0 |
| `<UNK>` | 1 |
| `<BOS>` | 2 |
| `<EOS>` | 3 |

These IDs are written into both `vocab.json` and `vocabulary_metadata.json`.

## Encoding

`encode(text)` normalizes and tokenizes input text, adds `<BOS>` and `<EOS>` by default, and returns integer token IDs.

Unknown token pieces map to `<UNK>`.

Optional padding to the configured maximum sequence length is supported by the tokenizer method, but no model input pipeline is implemented in Phase 8.

## Decoding

`decode(token_ids)` converts token IDs back to readable text using the ID-to-token mapping.

By default, special tokens are skipped during decoding.

## Vocabulary Settings

Current default settings:

| Setting | Value |
| --- | --- |
| Tokenizer type | BPE-style subword tokenizer |
| Requested vocabulary size | `8000` |
| Minimum frequency | `2` |
| Maximum sequence length | `128` |
| Text normalization | Unicode NFC, trim, repeated whitespace collapsed |

Because the compact training dataset is still small, the generated vocabulary may be smaller than the requested maximum size.

## Regenerating Artifacts

From the repository root, run:

```powershell
$env:PYTHONPATH='ai/src'
python -m consultlm_ai.tokenizer --dataset ai/data/raw/consultation_comments_with_general_396.csv --output-dir ai/tokenizer
```

If `python` is not available on PATH, use the local Python runtime configured for the development environment.

## Tests

Basic unit tests live in:

```text
ai/tests/test_tokenizer.py
```

The tests cover:

- Special token IDs.
- Vocabulary metadata.
- Encode and decode behavior.
- Unknown token handling.
- Artifact generation from a compact sample CSV.

## Out of Scope

The following are intentionally not implemented in Phase 8:

- Model code.
- Training code.
- Inference code.
- Encoded dataset pipeline.
- FastAPI routes.
- React UI.
- Supabase integration.
