# Evaluation Analysis

This document summarizes Phase 14 evaluation for the current trained ConsultLM checkpoint.

Phase 14 creates evaluation documentation and an accuracy improvement plan only. It does not add FastAPI, React, Supabase, deployment, or serving code.

## Evaluated Run

Latest metrics file:

```text
ai/experiments/phase12_training/local-training-run/training_metrics.json
```

Checkpoint:

```text
ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
```

Training configuration:

| Setting | Value |
| --- | ---: |
| Training rows | `80` |
| Validation rows | `20` |
| Epochs | `3` |
| Batch size | `16` |
| Learning rate | `0.0003` |
| Hidden size | `128` |
| Transformer layers | `2` |
| Attention heads | `4` |
| Max sequence length | `128` |

## Accuracy Summary

Validation metrics by epoch:

| Epoch | Sentiment accuracy | Emotion accuracy | Topic accuracy | Validation total loss |
| ---: | ---: | ---: | ---: | ---: |
| 1 | `0.15` | `0.10` | `0.15` | `5.3824` |
| 2 | `0.25` | `0.20` | `0.05` | `5.4393` |
| 3 | `0.20` | `0.15` | `0.05` | `5.5497` |

Best observed validation accuracy by task:

| Task | Best accuracy | Epoch |
| --- | ---: | ---: |
| Sentiment | `0.25` | 2 |
| Emotion | `0.20` | 2 |
| Topic | `0.15` | 1 |

The model is not yet useful for real decision support. These numbers should be treated as a pipeline smoke test, not as a quality benchmark.

## Loss Trend

Training loss decreases slightly:

| Epoch | Training total loss |
| ---: | ---: |
| 1 | `5.9252` |
| 2 | `5.7008` |
| 3 | `5.5619` |

Validation loss increases after epoch 1:

| Epoch | Validation total loss |
| ---: | ---: |
| 1 | `5.3824` |
| 2 | `5.4393` |
| 3 | `5.5497` |

This pattern suggests the model starts fitting the tiny training split but does not generalize to the tiny validation split.

## Error Analysis

The current training pipeline records aggregate accuracy only. It does not yet save per-row predictions, confusion matrices, or per-class precision and recall. Because of that, this Phase 14 error analysis is based on available aggregate metrics and known dataset constraints.

Likely error patterns:

- Sentiment errors are likely between `Mixed`, `Negative`, and `Positive`, because many realistic consultation comments contain both support and concern.
- Emotion errors are expected because emotion has 14 classes but only 100 total rows. Many classes have very few examples.
- Topic errors are surprising because the dataset has 5 balanced broad domains, but the validation split contains only 20 rows and the model has very little data to learn stable domain cues.
- The model may over-predict frequent or easier labels because there is not enough validation data to stabilize class behavior.
- Some comments include cross-domain language, such as healthcare access, school transport, or public service portals, which can blur topic boundaries.

Future evaluation should add:

- Per-row prediction export.
- Confusion matrices for sentiment, emotion, and topic.
- Per-class precision, recall, and F1.
- Examples of high-confidence incorrect predictions.
- Examples where all three heads are wrong.
- Exact-match accuracy across all heads.

## Why Accuracy Is Low

Accuracy is low for structural reasons:

1. The dataset has only 100 rows.
2. The training split has only 80 rows.
3. The validation split has only 20 rows, so each mistake changes accuracy by 5 percentage points.
4. The model predicts three tasks at once from the same small dataset.
5. Emotion classification has 14 possible labels, which is too many for the current dataset size.
6. The transformer has far more capacity than the sample dataset can support.
7. The vocabulary and model are trained from scratch rather than using pretrained language knowledge.
8. The dataset is synthetic/sample-style, not a broad real-world consultation corpus.
9. There is no class-weighting, early stopping, scheduler, or repeated-seed evaluation yet.
10. The training run used only 3 epochs, enough for pipeline validation but not for reliable optimization.

The current model mainly proves that the tokenizer, model, training loop, checkpointing, and inference path can execute end to end.

## Dataset Expansion Strategy

Recommended dataset expansion targets:

| Stage | Target size | Purpose |
| --- | ---: | --- |
| Pilot expansion | `500` to `1,000` rows | Stabilize basic sentiment and topic learning. |
| Initial model dataset | `5,000` to `10,000` rows | Train a meaningful local classifier. |
| Stronger multi-task dataset | `25,000+` rows | Improve emotion and fine-grained topic performance. |

Expansion priorities:

- Collect real consultation comments from multiple domains.
- Preserve privacy review before training use.
- Keep the same core labels: sentiment, emotion, topic.
- Add balanced examples for each sentiment class.
- Add many more examples for rare emotion labels such as `fear`, `sadness`, `urgency`, and `confusion`.
- Keep domain balance across healthcare, education, transport, public services, and government schemes.
- Add comments with clear mixed sentiment.
- Add comments with overlapping topics and mark them for reviewer discussion.
- Track source, collection date, and preprocessing version.

Minimum recommended examples per class:

- Sentiment: at least `500` examples per class.
- Topic: at least `500` examples per topic.
- Emotion: at least `200` examples per emotion for initial experiments, more for production-quality behavior.

## Training Improvements

Recommended training changes:

1. Add per-epoch checkpoint selection using validation macro F1.
2. Add early stopping.
3. Add learning-rate warmup and decay.
4. Train for more epochs once the dataset is larger.
5. Run multiple seeds and report mean and standard deviation.
6. Add class weights for imbalanced labels.
7. Add macro F1 and per-class metrics.
8. Save per-row validation predictions for error analysis.
9. Add confusion matrices for each head.
10. Compare against a simple baseline model before trusting the transformer.

Near-term training configuration to try after dataset expansion:

| Setting | Suggested value |
| --- | ---: |
| Epochs | `10` to `20` |
| Batch size | `16` or `32` |
| Learning rate | `0.0001` to `0.0003` |
| Weight decay | `0.01` |
| Early stopping patience | `3` |
| Selection metric | Validation macro F1 average |

## Model Improvement Roadmap

Recommended sequence:

1. Add evaluation exports and confusion matrices.
2. Add baseline models for comparison, such as TF-IDF plus logistic regression.
3. Improve dataset size and balance.
4. Rebuild tokenizer vocabulary on the expanded cleaned training data.
5. Re-train the current small transformer with early stopping and macro F1 tracking.
6. Tune model size only after the dataset is large enough.
7. Consider pretrained local embeddings or a small pretrained encoder if project constraints allow.
8. Consider splitting the multi-task model into separate models if one task harms another.
9. Add confidence scores through softmax probability reporting.
10. Add calibration analysis before any production usage.

Model-size changes should wait until data quality improves. A larger model will likely overfit the current 100-row dataset even more quickly.

## Next Evaluation Artifacts To Add

Future phases should create:

```text
ai/experiments/{run_id}/validation_predictions.csv
ai/experiments/{run_id}/confusion_matrix_sentiment.csv
ai/experiments/{run_id}/confusion_matrix_emotion.csv
ai/experiments/{run_id}/confusion_matrix_topic.csv
ai/experiments/{run_id}/evaluation_summary.json
```

These artifacts should not include sensitive raw text unless privacy review confirms it is safe.

## Conclusion

The current checkpoint is an end-to-end engineering milestone, not a high-accuracy model. The low accuracy is expected because the dataset is tiny, the validation set has only 20 examples, and the model is learning three tasks from scratch.

The most important next step is dataset expansion and richer evaluation reporting, not increasing model complexity.
