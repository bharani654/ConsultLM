# Evaluation Metrics

Future model evaluation should include both aggregate metrics and qualitative error analysis.

Recommended metrics:

- Accuracy for a simple overall signal.
- Precision, recall, and F1 score per sentiment class.
- Confusion matrix for class-level mistakes.
- Support count per label to detect class imbalance.

Evaluation should also include manually reviewed examples of incorrect predictions so dataset quality and model limitations are visible.

Phase 9 extends this plan for the first multi-task transformer architecture. Each output head should be evaluated separately:

- Sentiment metrics.
- Emotion metrics.
- Topic metrics.

Recommended head-level metrics:

- Accuracy.
- Macro precision.
- Macro recall.
- Macro F1.
- Per-class precision, recall, and F1.
- Confusion matrix.
- Support count per class.

An optional strict metric can measure exact-match accuracy across sentiment, emotion, and topic predictions together.

Phase 14 evaluates the current checkpoint in [Evaluation Analysis](evaluation-analysis.md). The current training run now records validation and test accuracy, macro precision, macro recall, macro F1, per-class precision/recall/F1/support, confusion matrices, and per-row prediction exports without raw comment text.
