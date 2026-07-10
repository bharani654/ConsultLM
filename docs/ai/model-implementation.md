# Model Implementation

This document describes the Phase 10 ConsultLM model architecture implementation.

Phase 10 implements only the PyTorch model architecture. It does not add a training pipeline, inference API, FastAPI, React, Supabase, or deployment code.

## Implemented Module

Model code lives in:

```text
ai/src/consultlm_ai/model.py
```

The module defines:

- `ConsultLMModelConfig`
- `ConsultLMTransformer`
- Label constants for sentiment, emotion, and topic heads

## Architecture

The implementation follows the approved Phase 9 architecture:

| Setting | Value |
| --- | ---: |
| Model type | Encoder-only transformer |
| Transformer layers | `2` |
| Attention heads | `4` |
| Hidden size | `128` |
| Feed-forward size | `256` |
| Max sequence length | `128` |
| Dropout | `0.10` |
| Positional encoding | Learned positional embeddings |

## Inputs

The model accepts:

```text
input_ids
attention_mask
```

`input_ids` must have shape:

```text
batch_size x sequence_length
```

`attention_mask` must have the same shape:

```text
batch_size x sequence_length
```

Mask values:

| Value | Meaning |
| --- | --- |
| `1` | Real token |
| `0` | Padding token |

The model rejects sequences longer than the configured maximum sequence length.

## Embeddings

The model uses:

- Token embeddings with `padding_idx=0`.
- Learned positional embeddings with length `128`.
- Embedding dropout.

## Encoder

The encoder is implemented with PyTorch's transformer encoder layers using:

- `batch_first=True`
- GELU activation
- Padding mask from `attention_mask`

The model pools the contextual representation of the first token, matching the planned `<BOS>` pooling strategy.

## Output Heads

The model returns a dictionary with three logits tensors:

```text
sentiment_logits
emotion_logits
topic_logits
```

Output shapes:

| Output | Shape |
| --- | --- |
| `sentiment_logits` | `batch_size x 4` |
| `emotion_logits` | `batch_size x 15` |
| `topic_logits` | `batch_size x 6` |

## Dependency

The implementation requires PyTorch:

```text
torch>=2.0
```

This dependency is declared in `pyproject.toml`.

## Tests

Model tests live in:

```text
ai/tests/test_model.py
```

The tests cover:

- Forward-pass output shapes.
- Padding-mask acceptance.
- Rejection of sequences longer than the configured maximum.

The tests are skipped automatically when PyTorch is not installed in the active Python environment.

Training pipeline behavior is planned separately in [Training Pipeline Design](training-pipeline-design.md). The model module remains architecture-only and does not include optimizer, loss, checkpoint, or training-loop code.

## Out of Scope

The following are intentionally not implemented in Phase 10:

- Training loop.
- Loss computation pipeline.
- Optimizer configuration.
- Dataset encoding pipeline.
- Model checkpointing.
- Inference API.
- FastAPI routes.
- React UI.
- Supabase integration.
- Deployment code.
