# Annotation Guidelines

These guidelines define how human annotators should label ConsultLM consultation comments.

The goal is consistency, auditability, and honest uncertainty. Annotators should not guess beyond the evidence in the comment.

## Annotation Principles

- Label what the comment says, not what the annotator believes is true.
- Label sentiment toward the consultation subject, proposal, service, or decision.
- Use the full comment context when available.
- Preserve uncertainty through `unclear`, confidence scores, and label notes.
- Do not add external knowledge unless the dataset source explicitly includes it.
- Do not expose personal data in label notes.

## Annotation Workflow

1. Read the full comment.
2. Identify the consultation domain and main topic.
3. Decide the sentiment label.
4. Assign a confidence score.
5. Assign emotion labels if emotion is visible.
6. Assign topic and category labels.
7. Decide whether the comment contains a recommendation.
8. Add notes for ambiguous or difficult cases.
9. Mark the row as `labeled`.
10. Send low-confidence or sensitive rows for review.

## Sentiment Annotation

Use exactly one sentiment label.

### `positive`

Use when the comment clearly supports, approves of, praises, or welcomes the consultation subject.

Signals:

- Agreement with the proposal.
- Satisfaction with service or process.
- Optimism about expected benefits.

### `negative`

Use when the comment clearly criticizes, opposes, rejects, or expresses dissatisfaction.

Signals:

- Concern that the proposal will cause harm.
- Dissatisfaction with service or process.
- Direct opposition to a plan.

### `neutral`

Use when the comment is factual, administrative, or descriptive without clear approval or disapproval.

Signals:

- Questions without implied criticism.
- Procedural statements.
- Balanced informational comments.

### `mixed`

Use when both positive and negative sentiment are meaningfully present.

Signals:

- Support for the idea but concern about implementation.
- Appreciation for one part and criticism of another.

### `unclear`

Use when sentiment cannot be determined reliably.

Signals:

- Too little context.
- Ambiguous wording.
- Sarcasm that cannot be confidently interpreted.
- Comment is off-topic or incomplete.

## Emotion Annotation

Emotion labels are optional. Do not invent emotion when the comment is only factual.

Use `emotion_primary` for the dominant emotion and `emotion_secondary` for additional clearly visible emotions.

Recommended emotion labels:

- `none`
- `approval`
- `gratitude`
- `satisfaction`
- `happiness`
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
- `neutral`

Use `neutral` when the comment is factual or calm but should still be explicitly taught as a neutral emotional tone. Use `none` when no emotional tone should be assigned.

Use `emotion_intensity` as:

- `none`: No visible emotion.
- `low`: Mild emotion.
- `medium`: Clear emotion.
- `high`: Strong emotion or repeated emotional language.

## Topic Annotation

Use `topic_primary` for the main issue discussed. Use `topic_secondary` only when additional issues are important to the meaning of the comment.

Recommended topics:

- `accessibility`
- `affordability`
- `availability`
- `communication`
- `cost`
- `equity`
- `implementation`
- `legal_or_policy`
- `quality`
- `safety`
- `staffing`
- `timeliness`
- `transparency`
- `environmental_impact`
- `community_impact`
- `technical_issue`
- `other`
- `unclear`

If a comment discusses many topics, choose the topic most central to the recommendation or sentiment.

For the compact model topic head, broad domain labels are `healthcare`, `education`, `transport`, `public_services`, `government_schemes`, and `general`. Use `general` for comments that are not about an e-consultation or public service domain.

## Recommendation Annotation

Use one recommendation label.

- `no_recommendation`: No action is requested.
- `support_current_plan`: The comment recommends accepting or continuing the current proposal.
- `oppose_current_plan`: The comment recommends rejecting or stopping the current proposal.
- `modify_plan`: The comment asks for a change to the proposal.
- `request_information`: The comment asks for more detail or evidence.
- `request_service_improvement`: The comment asks for operational improvement.
- `raise_risk`: The comment warns about risk or harm.
- `other_recommendation`: A recommendation exists but does not fit another label.
- `unclear`: A recommendation may exist but is not interpretable.

Use `actionability_label` to describe whether a decision-maker could act on the comment:

- `not_actionable`: No clear action can be taken.
- `partly_actionable`: Some direction exists, but details are missing.
- `actionable`: Clear action or decision is requested.
- `requires_follow_up`: Action may be possible, but more information is needed.

## Confidence Scoring

Use `sentiment_confidence` to record labeling certainty.

- `1.00`: Obvious label.
- `0.80`: Clear label with minor ambiguity.
- `0.60`: Plausible label with meaningful uncertainty.
- `0.40`: Weak label that needs review.
- `0.20`: Very uncertain label.
- `0.00`: Not usable.

Rows below `0.60` should be reviewed before training use.

## Review and Adjudication

Rows should be reviewed when:

- Confidence is below `0.60`.
- The comment contains possible personal data.
- The comment contains multiple conflicting sentiments.
- The topic or recommendation is unclear.
- Annotators disagree.

Adjudicated labels should set:

- `annotation_status` to `adjudicated`.
- `label_source` to `adjudicated_human`.
- `reviewer_id` when available.
- `label_notes` with a short reason.
