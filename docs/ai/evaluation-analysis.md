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
| Training rows | `196` |
| Validation rows | `42` |
| Test rows | `42` |
| Epochs | `12` |
| Batch size | `16` |
| Learning rate | `0.0003` |
| Hidden size | `128` |
| Transformer layers | `2` |
| Attention heads | `4` |
| Max sequence length | `128` |

## Accuracy Summary

The improved run uses `ai/data/raw/consultation_comments_expanded_280.csv`.

Dataset balance:

| Label group | Balance |
| --- | ---: |
| Sentiment | `70` rows per sentiment |
| Emotion | `20` rows per emotion |
| Topic | `56` rows per topic |

Validation metrics by selected epoch:

| Epoch | Sentiment accuracy | Emotion accuracy | Topic accuracy | Validation total loss |
| ---: | ---: | ---: | ---: | ---: |
| 1 | `0.3095` | `0.0476` | `0.0714` | `5.6875` |
| 4 | `0.6905` | `0.4286` | `0.6190` | `4.5580` |
| 8 | `0.9762` | `0.5714` | `0.8095` | `2.0981` |
| 12 | `0.9524` | `0.7381` | `0.9048` | `1.2014` |

Final validation and test metrics:

| Split | Task | Accuracy | Macro precision | Macro recall | Macro F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| Validation | Sentiment | `0.9524` | `0.9583` | `0.9583` | `0.9583` |
| Validation | Emotion | `0.7381` | `0.8036` | `0.8036` | `0.7633` |
| Validation | Topic | `0.9048` | `0.8800` | `0.9229` | `0.8960` |
| Test | Sentiment | `0.9762` | `0.9773` | `0.9722` | `0.9734` |
| Test | Emotion | `0.8333` | `0.8524` | `0.8548` | `0.8215` |
| Test | Topic | `0.9524` | `0.9714` | `0.9278` | `0.9443` |

These metrics are computed on held-out validation and test rows, not on the training rows. The model is improved, but it is still trained on a small synthetic dataset, so these numbers show better fit on the expanded sample, not production readiness.

## Loss Trend

Training loss decreases clearly:

| Epoch | Training total loss |
| ---: | ---: |
| 1 | `5.9006` |
| 4 | `4.9325` |
| 8 | `2.0897` |
| 12 | `0.7585` |

Validation loss also decreases:

| Epoch | Validation total loss |
| ---: | ---: |
| 1 | `5.6875` |
| 4 | `4.5580` |
| 8 | `2.0981` |
| 12 | `1.2014` |

This pattern shows that the expanded balanced sample is easier for the model to learn than the original 100-row sample.

## Evaluation Artifacts

The current training pipeline now saves per-row predictions without raw comment text, confusion matrices, and per-class precision, recall, F1, and support.

Generated validation artifacts:

```text
ai/experiments/phase12_training/local-training-run/validation_predictions.csv
ai/experiments/phase12_training/local-training-run/validation_confusion_matrix_sentiment.csv
ai/experiments/phase12_training/local-training-run/validation_confusion_matrix_emotion.csv
ai/experiments/phase12_training/local-training-run/validation_confusion_matrix_topic.csv
ai/experiments/phase12_training/local-training-run/validation_classification_report_sentiment.csv
ai/experiments/phase12_training/local-training-run/validation_classification_report_emotion.csv
ai/experiments/phase12_training/local-training-run/validation_classification_report_topic.csv
```

Generated test artifacts:

```text
ai/experiments/phase12_training/local-training-run/test_predictions.csv
ai/experiments/phase12_training/local-training-run/test_confusion_matrix_sentiment.csv
ai/experiments/phase12_training/local-training-run/test_confusion_matrix_emotion.csv
ai/experiments/phase12_training/local-training-run/test_confusion_matrix_topic.csv
ai/experiments/phase12_training/local-training-run/test_classification_report_sentiment.csv
ai/experiments/phase12_training/local-training-run/test_classification_report_emotion.csv
ai/experiments/phase12_training/local-training-run/test_classification_report_topic.csv
```

The combined JSON summary is:

```text
ai/experiments/phase12_training/local-training-run/evaluation_summary.json
```

## Error Analysis

Observed and likely error patterns:

- Sentiment errors are likely between `Mixed`, `Negative`, and `Positive`, because many realistic consultation comments contain both support and concern.
- Emotion errors still happen because emotion has 14 classes and many comments can express more than one feeling.
- A local check showed a transport anger sentence could still be predicted as `skepticism`, so emotion quality is better but not perfect.
- Topic prediction improved because each topic now has clearer repeated domain words.
- The model may still learn template wording from the synthetic dataset instead of broad real-world language.
- Some comments include cross-domain language, such as healthcare access, school transport, or public service portals, which can blur topic boundaries.

Future evaluation should add:

- Examples of high-confidence incorrect predictions.
- Examples where all three heads are wrong.
- Exact-match accuracy across all heads.

## Why Accuracy Is Low

The original accuracy was low for structural reasons:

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

The improved run addresses the biggest near-term issue by expanding and balancing the sample dataset. The model still needs real-world data and stronger evaluation before it can be trusted.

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
- Keep emotion labels balanced so `frustration` does not dominate predictions.
- Add many more examples for labels such as `fear`, `sadness`, `urgency`, `confusion`, `skepticism`, and `disappointment`.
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

1. Add baseline models for comparison, such as TF-IDF plus logistic regression.
2. Improve dataset size and balance.
3. Rebuild tokenizer vocabulary on the expanded cleaned training data.
4. Re-train the current small transformer with early stopping and macro F1 tracking.
5. Tune model size only after the dataset is large enough.
6. Consider pretrained local embeddings or a small pretrained encoder if project constraints allow.
7. Consider splitting the multi-task model into separate models if one task harms another.
8. Add confidence scores through softmax probability reporting.
9. Add calibration analysis before any production usage.

Model-size changes should wait until data quality improves. A larger model will likely overfit the current 100-row dataset even more quickly.

## Conclusion

The updated checkpoint is better than the first run. It uses a balanced 280-row dataset, trains on 196 rows only, and evaluates on separate 42-row validation and 42-row test splits.

It is still not a production-quality model. The most important next step is to collect more real consultation comments and test with comments that do not follow the synthetic training templates.
