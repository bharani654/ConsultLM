# Labeling Guidelines

Consultation sentiment labels should be consistent and reviewable.

For the full Phase 3 annotation workflow, see [Annotation Guidelines](annotation-guidelines.md).

Core labeling rules:

- Label the sentiment expressed toward the consultation subject, not the annotator's agreement with the comment.
- Do not force ambiguous comments into confident labels.
- Preserve reviewer notes when a label is difficult.
- Remove personally identifiable information before training.
- Keep original text separate from cleaned text if cleaning is performed later.
- Use `unclear` when the text does not provide enough evidence.
- Use confidence scores to make uncertainty visible.
