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
