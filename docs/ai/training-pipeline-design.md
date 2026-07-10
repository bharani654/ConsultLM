# Training Pipeline Design

This document defines the planned ConsultLM training pipeline.

Phase 11 is documentation only. It does not implement training code, inference code, FastAPI, React, Supabase, deployment, or serving behavior.

## Training Goal

The training pipeline should fine-tune the Phase 10 encoder-only transformer for three supervised classification tasks:

- Sentiment classification.
- Primary emotion classification.
- Topic classification.

The first training pipeline should be reproducible, small enough for local/offline use, and explicit about dataset versions, tokenizer versions, model configuration, and checkpoint lineage.

## Pipeline Overview

Planned training flow:

1. Load training configuration.
2. Validate dataset paths and artifact versions.
3. Load cleaned dataset splits.
4. Encode comment text with the Phase 8 tokenizer.
5. Convert labels into numeric class IDs.
6. Build batches with `input_ids`, `attention_mask`, and task labels.
7. Initialize the Phase 10 model architecture.
8. Run multi-task training.
9. Evaluate on the validation split after each epoch.
10. Save checkpoints.
11. Apply early stopping.
12. Write logs and final run metadata.

## Dataset Loading

The training pipeline should load only cleaned and validated data.

Expected source:

```text
ai/data/processed/
```

Training should not read directly from `ai/data/raw/` except in explicit debugging workflows. Raw sample data is useful for Phase 8 tokenizer artifacts, but model training should depend on processed data.

Required dataset fields for the first model:

| Field | Purpose |
| --- | --- |
| `id` or `record_id` | Stable row tracking. |
| `comment` or `comment_text_clean` | Input text. |
| `sentiment` or `sentiment_label` | Sentiment target. |
| `emotion` or `emotion_primary` | Emotion target. |
| `topic` or `topic_primary` | Topic target. |
| `split` | Train, validation, or test assignment. |

Rows should be excluded from training when:

- Required fields are missing.
- Comment text is empty after preprocessing.
- Labels are invalid.
- The row requires privacy review.
- The row belongs to validation, test, or holdout split.

## Dataset Splits

Training should use the split strategy documented in [Dataset Split Strategy](dataset-split-strategy.md).

Recommended split:

| Split | Purpose |
| --- | --- |
| `train` | Model parameter updates. |
| `validation` | Early stopping and model selection. |
| `test` | Final evaluation only. |

The test set must not be used for early stopping, hyperparameter tuning, threshold selection, or checkpoint selection.

## Tokenization and Encoding

The training pipeline should use the Phase 8 tokenizer artifacts:

```text
ai/tokenizer/vocab.json
ai/tokenizer/id_to_token.json
ai/tokenizer/vocabulary_metadata.json
```

For each comment:

1. Normalize text according to the tokenizer rules.
2. Encode text into token IDs.
3. Add `<BOS>` and `<EOS>`.
4. Truncate only according to the configured maximum sequence length.
5. Pad to the configured maximum sequence length.
6. Produce an `attention_mask`.

Expected model inputs:

```text
input_ids: batch_size x 128
attention_mask: batch_size x 128
```

The tokenizer version used for training must be recorded in the run metadata.

## Label Encoding

Labels should be converted to integer IDs using stable mappings.

Sentiment labels:

| Label | ID |
| --- | ---: |
| `Positive` | 0 |
| `Negative` | 1 |
| `Neutral` | 2 |
| `Mixed` | 3 |

Emotion labels:

| Label | ID |
| --- | ---: |
| `none` | 0 |
| `approval` | 1 |
| `gratitude` | 2 |
| `satisfaction` | 3 |
| `happiness` | 4 |
| `hope` | 5 |
| `trust` | 6 |
| `concern` | 7 |
| `frustration` | 8 |
| `anger` | 9 |
| `disappointment` | 10 |
| `fear` | 11 |
| `confusion` | 12 |
| `skepticism` | 13 |
| `sadness` | 14 |
| `urgency` | 15 |
| `neutral` | 16 |

Topic labels:

| Label | ID |
| --- | ---: |
| `healthcare` | 0 |
| `education` | 1 |
| `transport` | 2 |
| `public_services` | 3 |
| `government_schemes` | 4 |
| `general` | 5 |

Any future change to label IDs must create a new training configuration version.

## Batching

Each batch should include:

```text
input_ids
attention_mask
sentiment_labels
emotion_labels
topic_labels
record_ids
```

Recommended initial batch size:

```text
16
```

Batch-size guidance:

- Use `8` for very limited CPU or memory environments.
- Use `16` as the default local/offline setting.
- Use `32` only after confirming memory headroom.

Shuffling:

- Training batches should be shuffled each epoch.
- Validation and test batches should not be shuffled.

## Model Initialization

The training pipeline should instantiate the Phase 10 model:

```text
ConsultLMTransformer
```

Initial model settings:

| Setting | Value |
| --- | ---: |
| Transformer layers | `2` |
| Attention heads | `4` |
| Hidden size | `128` |
| Feed-forward size | `256` |
| Max sequence length | `128` |
| Dropout | `0.10` |

`vocab_size` should come from the tokenizer vocabulary artifact.

## Optimizer

Recommended optimizer:

```text
AdamW
```

Recommended initial settings:

| Setting | Value |
| --- | ---: |
| Learning rate | `0.0003` |
| Weight decay | `0.01` |
| Betas | `(0.9, 0.999)` |
| Epsilon | `1e-8` |

Gradient clipping should be planned:

```text
max_grad_norm = 1.0
```

Gradient clipping helps keep early local experiments stable.

## Learning Rate Schedule

Recommended first schedule:

```text
linear warmup followed by linear decay
```

Initial settings:

| Setting | Value |
| --- | ---: |
| Warmup ratio | `0.10` |
| Minimum learning rate | `0.0` |

If the future implementation avoids schedulers initially, the run must document that a fixed learning rate was used.

## Multi-Task Loss Calculation

The model returns:

```text
sentiment_logits
emotion_logits
topic_logits
```

Each head should use cross-entropy loss:

```text
sentiment_loss = cross_entropy(sentiment_logits, sentiment_labels)
emotion_loss = cross_entropy(emotion_logits, emotion_labels)
topic_loss = cross_entropy(topic_logits, topic_labels)
```

Initial total loss:

```text
total_loss = sentiment_loss + emotion_loss + topic_loss
```

Configurable weighted loss:

```text
total_loss =
  sentiment_weight * sentiment_loss +
  emotion_weight * emotion_loss +
  topic_weight * topic_loss
```

Recommended initial weights:

| Task | Weight |
| --- | ---: |
| Sentiment | `1.0` |
| Emotion | `1.0` |
| Topic | `1.0` |

Future class weighting may be added when class imbalance is measured.

## Training Loop Design

Each epoch should:

1. Set model to training mode.
2. Iterate over shuffled training batches.
3. Move tensors to configured device.
4. Run forward pass.
5. Compute all task losses.
6. Combine losses.
7. Backpropagate.
8. Clip gradients.
9. Run optimizer step.
10. Run scheduler step, if configured.
11. Clear gradients.
12. Accumulate training metrics.

The loop should log task-specific losses as well as total loss.

## Validation

Validation should run after each epoch.

Validation steps:

1. Set model to evaluation mode.
2. Disable gradient calculation.
3. Iterate over validation batches.
4. Compute validation losses.
5. Compute predictions for each head.
6. Aggregate metrics for sentiment, emotion, and topic.
7. Save validation summary for the epoch.

Recommended validation metrics per task:

- Accuracy.
- Macro precision.
- Macro recall.
- Macro F1.
- Per-class F1.
- Support count.

Primary checkpoint selection metric:

```text
validation_macro_f1_average
```

Where:

```text
validation_macro_f1_average =
  (sentiment_macro_f1 + emotion_macro_f1 + topic_macro_f1) / 3
```

## Checkpoint Saving

Checkpoints should be saved in a future artifact folder such as:

```text
ai/experiments/{run_id}/checkpoints/
```

Each checkpoint should include:

- Model state.
- Model configuration.
- Tokenizer version.
- Vocabulary metadata reference.
- Label mappings.
- Training configuration.
- Epoch number.
- Global step.
- Optimizer state.
- Scheduler state, if used.
- Validation metrics.
- Random seed.

Recommended checkpoint files:

```text
checkpoint_epoch_001.pt
checkpoint_epoch_002.pt
best_model.pt
checkpoint_metadata.json
```

Phase 12 implements checkpoint writing for the sample training pipeline. See [Training Implementation](training-implementation.md) for the current output files.

## Checkpoint Versioning

Checkpoint versioning should include a stable run ID.

Recommended run ID format:

```text
clm-train-YYYYMMDD-HHMMSS
```

Recommended checkpoint metadata fields:

```json
{
  "run_id": "clm-train-YYYYMMDD-HHMMSS",
  "checkpoint_version": "checkpoint-0.1.0",
  "model_version": "consultlm-transformer-0.1.0",
  "tokenizer_version": "vocab-0.1.0",
  "dataset_version": "to_be_defined",
  "training_config_version": "train-config-0.1.0",
  "epoch": 1,
  "global_step": 100,
  "selection_metric": "validation_macro_f1_average"
}
```

Version increment guidance:

| Change | Version impact |
| --- | --- |
| Model architecture changes | New model version |
| Label mappings change | New model and config version |
| Tokenizer vocabulary changes | New run and metadata reference |
| Dataset split changes | New run and dataset version |
| Training hyperparameters change | New training config version |
| Re-run with same config and new seed | New run ID |

Older checkpoints should not be overwritten.

## Early Stopping

Early stopping should monitor validation performance.

Recommended monitor:

```text
validation_macro_f1_average
```

Recommended initial settings:

| Setting | Value |
| --- | ---: |
| Patience | `3` validation checks |
| Minimum delta | `0.001` |
| Mode | `max` |

Training should stop when the monitored metric does not improve by at least `minimum_delta` for `patience` consecutive validation checks.

The best checkpoint should be selected by the monitored validation metric, not by training loss.

## Logging

Training should produce both human-readable and machine-readable logs.

Recommended logs:

```text
ai/experiments/{run_id}/logs/train_log.jsonl
ai/experiments/{run_id}/logs/validation_log.jsonl
ai/experiments/{run_id}/logs/run_summary.md
```

Log fields:

- Timestamp.
- Run ID.
- Epoch.
- Global step.
- Learning rate.
- Total training loss.
- Task-specific training losses.
- Validation losses.
- Validation metrics per task.
- Early stopping state.
- Checkpoint path.

Logs must not include raw sensitive comment text.

## Training Config File Structure

Future training config files should be stored in a dedicated config folder, for example:

```text
ai/configs/training/
```

Suggested file:

```text
consultlm_transformer_base.yaml
```

No config files are created in Phase 11.

Recommended structure:

```yaml
config_version: train-config-0.1.0
run:
  seed: 42
  device: auto
  output_dir: ai/experiments

data:
  dataset_path: ai/data/processed/consultation_comments_clean.csv
  train_split: train
  validation_split: validation
  test_split: test
  text_column: comment_text_clean
  id_column: record_id

tokenizer:
  vocab_path: ai/tokenizer/vocab.json
  id_to_token_path: ai/tokenizer/id_to_token.json
  metadata_path: ai/tokenizer/vocabulary_metadata.json
  max_sequence_length: 128

model:
  model_version: consultlm-transformer-0.1.0
  hidden_size: 128
  num_transformer_layers: 2
  num_attention_heads: 4
  feedforward_size: 256
  dropout: 0.10

training:
  batch_size: 16
  epochs: 20
  learning_rate: 0.0003
  weight_decay: 0.01
  warmup_ratio: 0.10
  max_grad_norm: 1.0

loss:
  sentiment_weight: 1.0
  emotion_weight: 1.0
  topic_weight: 1.0

early_stopping:
  monitor: validation_macro_f1_average
  mode: max
  patience: 3
  minimum_delta: 0.001

checkpointing:
  save_best: true
  save_last: true
  monitor: validation_macro_f1_average

logging:
  log_every_steps: 10
  save_jsonl: true
  save_summary: true
```

## Reproducibility Rules

Each future training run should record:

- Git commit hash, when available.
- Dataset version.
- Tokenizer version.
- Vocabulary artifact paths.
- Training config version.
- Model version.
- Random seed.
- Device used.
- Python version.
- PyTorch version.
- Start and end timestamps.

## Training Limitations

Known limitations for the first training pipeline:

- The Phase 4 sample dataset is too small for meaningful model quality claims.
- Metrics from small validation sets will be unstable.
- Emotion labels may be noisy or subjective.
- Topic labels currently represent broad domains.
- Local/offline training limits model size and tuning.
- The tokenizer vocabulary may need rebuilding after larger processed datasets are created.
- Early stopping can overfit validation behavior when validation data is small.

Initial training should be treated as an engineering validation step, not a production model.

## Out of Scope

The following were explicitly out of scope for Phase 11. Phase 12 implements the local training pipeline only; these remain out of scope:

- Inference code.
- FastAPI routes.
- React UI.
- Supabase integration.
- Deployment code.
