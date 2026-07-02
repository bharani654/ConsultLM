# Dataset Split Strategy

ConsultLM should use stable train, validation, and test splits so evaluation remains trustworthy over time.

## Recommended Split

- Training: 70 percent.
- Validation: 15 percent.
- Test: 15 percent.

## Split Definitions

### Training

Used to fit future models.

Training data can grow over time, but any major change should be documented because it affects comparison with older experiments.

### Validation

Used for model selection, threshold decisions, and development feedback.

Validation results may guide design decisions, so they should not be treated as final performance.

### Test

Used only for final evaluation after a model or baseline is selected.

The test set should remain stable and should not be inspected repeatedly to guide development.

## Holdout Split

Use `holdout` for sensitive, newly collected, or high-value examples reserved for later audit.

Holdout rows should not be used for routine model development.

## Splitting Rules

- Split after privacy review and deduplication review.
- Keep near-duplicate comments in the same split.
- Preserve label distribution across splits where possible.
- Preserve domain distribution across splits where possible.
- Do not place comments from the same consultation response batch across multiple splits if that risks leakage.
- Keep the test set stable once established.

## Stratification Targets

When enough data exists, splits should be stratified by:

- `sentiment_label`
- `consultation_domain`
- `topic_primary`
- `recommendation_label`

Emotion labels can be stratified later when there is enough coverage.

## Small Dataset Guidance

If the dataset is still small:

- Keep a manually reviewed test set.
- Avoid overinterpreting model metrics.
- Prefer qualitative error analysis.
- Consider cross-validation for baseline research, while preserving a final untouched test set.
