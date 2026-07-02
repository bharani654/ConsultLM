# Training Implementation

This document describes the Phase 12 ConsultLM training pipeline implementation.

Phase 12 implements only the local PyTorch training pipeline. It does not add inference API, FastAPI, React, Supabase, deployment, or serving code.

## Implemented Module

Training code lives in:

```text
ai/src/consultlm_ai/training.py
```

The module provides:

- Sample CSV loading.
- Label validation and label-to-ID encoding.
- Deterministic train/validation split.
- PyTorch `Dataset` and `DataLoader` creation.
- Tokenizer-based `input_ids` and `attention_mask` creation.
- Multi-task model training.
- Cross-entropy loss for sentiment, emotion, and topic.
- Model checkpoint saving.
- Training metrics saving.

## Source Dataset

The Phase 12 implementation trains from the Phase 4 sample CSV:

```text
ai/data/raw/consultation_comments_sample_100.csv
```

This is intentionally a sample training path for early engineering validation. Future production-quality training should use cleaned processed datasets from `ai/data/processed/`.

## Tokenizer Artifacts

The training pipeline uses existing Phase 8 tokenizer artifacts:

```text
ai/tokenizer/vocab.json
ai/tokenizer/vocabulary_metadata.json
```

Each comment is encoded into:

```text
input_ids
attention_mask
```

The default maximum sequence length is:

```text
128
```

## Label Encoding

The implementation uses the Phase 10 label constants.

Sentiment:

- `Positive`
- `Negative`
- `Neutral`
- `Mixed`

Emotion:

- `none`
- `approval`
- `gratitude`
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

Topic:

- `healthcare`
- `education`
- `transport`
- `public_services`
- `government_schemes`

Invalid labels raise an error before training starts.

## Train/Validation Split

The default split is deterministic:

| Split | Ratio |
| --- | ---: |
| Train | `80%` |
| Validation | `20%` |

The default random seed is:

```text
42
```

## Training Defaults

Default training settings:

| Setting | Value |
| --- | ---: |
| Epochs | `3` |
| Batch size | `16` |
| Learning rate | `0.0003` |
| Weight decay | `0.01` |
| Max grad norm | `1.0` |
| Device | `auto` |

The model architecture defaults remain:

| Setting | Value |
| --- | ---: |
| Transformer layers | `2` |
| Attention heads | `4` |
| Hidden size | `128` |
| Feed-forward size | `256` |
| Max sequence length | `128` |

## Losses

The training step computes:

```text
sentiment_loss = cross_entropy(sentiment_logits, sentiment_labels)
emotion_loss = cross_entropy(emotion_logits, emotion_labels)
topic_loss = cross_entropy(topic_logits, topic_labels)
```

The default total loss is:

```text
total_loss = sentiment_loss + emotion_loss + topic_loss
```

The implementation supports configurable task weights through `TrainingConfig`.

## Metrics

Training metrics include average losses per epoch:

- `total_loss`
- `sentiment_loss`
- `emotion_loss`
- `topic_loss`

Validation metrics include the same losses plus:

- `sentiment_accuracy`
- `emotion_accuracy`
- `topic_accuracy`

Future phases may add macro F1, confusion matrices, and early stopping.

## Outputs

Training outputs are written under:

```text
ai/experiments/phase12_training/{run_id}/
```

Generated files:

```text
model_checkpoint.pt
training_metrics.json
training_config.json
```

`ai/experiments/` remains ignored by Git because checkpoints are generated artifacts.

## Running Training

From the repository root:

```powershell
$env:PYTHONPATH='ai/src'
python -m consultlm_ai.training
```

Optional example:

```powershell
$env:PYTHONPATH='ai/src'
python -m consultlm_ai.training --epochs 1 --batch-size 16 --run-id phase12-smoke-test
```

PyTorch must be installed in the active Python environment.

## Tests

Training tests live in:

```text
ai/tests/test_training.py
```

They cover:

- Loading the sample dataset.
- Creating deterministic train/validation splits.
- Dataset item encoding into model inputs and labels.
- Writing checkpoint and metrics with a small training config.

The tests are skipped automatically when PyTorch is unavailable.

## Out of Scope

The following are intentionally not implemented in Phase 12:

- Inference API.
- FastAPI routes.
- React UI.
- Supabase integration.
- Deployment code.
- Production experiment tracking service.
- Hyperparameter search.
