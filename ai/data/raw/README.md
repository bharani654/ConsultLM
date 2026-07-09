# Raw Data

This folder is reserved for original imported consultation comment datasets.

Raw files should be treated as immutable inputs. Any cleaning or transformation should produce files in another data folder.

## Phase 4 Sample Dataset

`consultation_comments_sample_100.csv` is a small source-control-safe sample dataset created for Phase 4 dataset preparation.

The file contains 100 realistic consultation-style comments across healthcare, education, transport, public services, and government schemes. It uses the Phase 4 compact schema requested for sample collection:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

The sample includes Positive, Negative, Neutral, and Mixed sentiment examples. It is intended for dataset review and documentation only; it does not include any model, tokenizer, training, inference, frontend, backend, or API implementation.

## Expanded Training Dataset

`consultation_comments_expanded_280.csv` was added to improve the first local model checkpoint.

The file keeps the same compact schema:

```text
id,comment,sentiment,emotion,topic,recommendation,confidence_score
```

It contains 280 clear consultation-style comments:

- 70 Positive, 70 Negative, 70 Neutral, and 70 Mixed examples.
- 20 examples for each emotion label.
- 56 examples for each topic.

This dataset is still small and synthetic, but it is more balanced than the first 100-row sample. It is used for the improved local training run.
