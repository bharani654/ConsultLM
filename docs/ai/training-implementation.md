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
- Deterministic train/validation/test split.
- PyTorch `Dataset` and `DataLoader` creation.
- Tokenizer-based `input_ids` and `attention_mask` creation.
- Multi-task model training.
- Cross-entropy loss for sentiment, emotion, and topic.
- Model checkpoint saving.
- Training metrics saving.

## Source Dataset

The first Phase 12 implementation trained from the Phase 4 sample CSV:

```text
ai/data/raw/consultation_comments_sample_100.csv
```

The improved local checkpoint now trains from:

```text
ai/data/raw/consultation_comments_expanded_280.csv
```

This expanded dataset is still small, but it is more balanced:

- 280 total rows.
- 70 rows for each sentiment label.
- 20 rows for each emotion label.
- 56 rows for each topic label.

Future production-quality training should use cleaned processed datasets from `ai/data/processed/`.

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

## Train/Validation/Test Split

The default split is deterministic:

| Split | Ratio |
| --- | ---: |
| Train | `70%` |
| Validation | `15%` |
| Test | `15%` |

The default random seed is:

```text
42
```

## Training Defaults

Default training settings:

| Setting | Value |
| --- | ---: |
| Epochs | `12` for the improved local run |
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
- Macro precision, recall, and F1 for each head.
- Per-class precision, recall, F1, and support for each head.
- Confusion matrices for each head.

The test split is evaluated once after training completes. Training metrics are not reported as model accuracy.

The improved local run reached the following final validation and test metrics:

| Split | Task | Accuracy | Macro precision | Macro recall | Macro F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| Validation | Sentiment | `0.9524` | `0.9583` | `0.9583` | `0.9583` |
| Validation | Emotion | `0.7381` | `0.8036` | `0.8036` | `0.7633` |
| Validation | Topic | `0.9048` | `0.8800` | `0.9229` | `0.8960` |
| Test | Sentiment | `0.9762` | `0.9773` | `0.9722` | `0.9734` |
| Test | Emotion | `0.8333` | `0.8524` | `0.8548` | `0.8215` |
| Test | Topic | `0.9524` | `0.9714` | `0.9278` | `0.9443` |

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
evaluation_summary.json
validation_predictions.csv
test_predictions.csv
validation_confusion_matrix_sentiment.csv
validation_confusion_matrix_emotion.csv
validation_confusion_matrix_topic.csv
test_confusion_matrix_sentiment.csv
test_confusion_matrix_emotion.csv
test_confusion_matrix_topic.csv
validation_classification_report_sentiment.csv
validation_classification_report_emotion.csv
validation_classification_report_topic.csv
test_classification_report_sentiment.csv
test_classification_report_emotion.csv
test_classification_report_topic.csv
```

`ai/experiments/` remains ignored by Git because checkpoints are generated artifacts.

## Running Training

From the repository root:

```powershell
$env:PYTHONPATH='ai/src'
python -m consultlm_ai.training --dataset-path ai/data/raw/consultation_comments_expanded_280.csv --run-id local-training-run --epochs 12 --batch-size 16 --learning-rate 0.0003 --validation-ratio 0.15 --test-ratio 0.15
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
- Creating deterministic train/validation/test splits.
- Dataset item encoding into model inputs and labels.
- Writing checkpoint, metrics, confusion matrices, and classification reports with a small training config.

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
