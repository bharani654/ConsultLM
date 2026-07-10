# Model Architecture

This document defines the first planned ConsultLM model architecture.

Phase 9 is documentation only. It does not implement model code, training code, inference code, FastAPI, React, or Supabase integration.

## Architecture Goal

The first ConsultLM model should classify public consultation comments into multiple useful labels:

- Sentiment.
- Emotion.
- Topic.

The model should be small enough for local and offline experimentation, while still expressive enough to learn context-sensitive language patterns such as negation, mixed sentiment, and domain-specific phrasing.

## Why a Small Transformer-Based Model

Consultation comments often contain short but context-dependent statements:

```text
The new route is helpful, but the evening schedule is still too limited.
```

A simple bag-of-words model may notice words such as `helpful` and `limited`, but it has limited ability to understand how they interact. A small transformer encoder can model relationships between tokens across the sentence, including:

- Negation: `not reliable`, `no clear process`.
- Contrast: `helpful, but too limited`.
- Domain context: `clinic`, `scholarship`, `bus pass`, `service counter`.
- Multi-label signals where one comment has sentiment, emotion, and topic information.

A small transformer is preferred over a large model because ConsultLM is designed for local-first, offline-friendly development. The first architecture should favor reproducibility, transparency, and low hardware requirements over maximum benchmark performance.

## Input Format

The Phase 8 tokenizer produces integer token IDs from comment text.

Model input should use:

```text
input_ids
attention_mask
```

Optional future fields:

```text
token_type_ids
record_id
labels
```

### `input_ids`

`input_ids` is a fixed-length list of token IDs:

```text
[<BOS>, token_1, token_2, ..., token_n, <EOS>, <PAD>, ...]
```

The current planned maximum sequence length is:

```text
128 tokens
```

### `attention_mask`

`attention_mask` marks real tokens versus padding:

| Value | Meaning |
| --- | --- |
| `1` | Real token, including `<BOS>` and `<EOS>`. |
| `0` | Padding token `<PAD>`. |

The transformer should use this mask so padding tokens do not affect contextual representations.

## Embedding Layer

The embedding layer converts token IDs into dense vectors.

Planned embedding components:

- Token embedding.
- Positional embedding.
- Optional dropout.

Recommended first configuration:

| Setting | Value |
| --- | ---: |
| Vocabulary size | From `ai/tokenizer/vocab.json` metadata |
| Embedding dimension | `128` |
| Dropout | `0.10` |
| Padding index | `<PAD>` ID, currently `0` |

The token embedding table shape should be:

```text
vocabulary_size x embedding_dimension
```

The embedding layer should keep the `<PAD>` embedding isolated from meaningful token representations where supported by the future framework.

## Positional Encoding

Transformer encoders need position information because self-attention does not inherently know token order.

Recommended first approach:

```text
Learned positional embeddings
```

Reasons:

- The maximum sequence length is fixed and small.
- Learned positions are simple to implement in a future local model.
- They work well for classification tasks with bounded sequence length.

Planned positional embedding table shape:

```text
max_sequence_length x embedding_dimension
```

For the first architecture:

```text
128 x 128
```

Sinusoidal positional encoding can remain a future alternative if the project needs deterministic position encodings without learned parameters.

## Encoder or Decoder Choice

ConsultLM should use an encoder-only transformer for the first model.

Chosen architecture:

```text
Tokenizer output -> embeddings -> transformer encoder -> pooled representation -> classification heads
```

Why encoder-only:

- The task is classification, not text generation.
- All input tokens should attend to each other bidirectionally.
- Encoder-only models are simpler and lighter than encoder-decoder or decoder-only models for this use case.
- Decoder behavior is unnecessary because ConsultLM is not generating consultation text.

Decoder and encoder-decoder architectures are out of scope for the first model.

## Transformer Encoder Block

Recommended first encoder stack:

| Setting | Value |
| --- | ---: |
| Encoder layers | `2` |
| Attention heads | `4` |
| Hidden size | `128` |
| Feed-forward size | `256` |
| Dropout | `0.10` |
| Activation | GELU or ReLU |
| Maximum sequence length | `128` |

This is intentionally small for local/offline training.

The encoder should consume:

- Token embeddings.
- Positional embeddings.
- Attention mask.

The encoder should output contextual token representations with shape:

```text
batch_size x max_sequence_length x hidden_size
```

## Pooling Strategy

For classification, the model needs one vector per comment.

Recommended first approach:

```text
Use the contextual representation of the <BOS> token as the pooled sequence representation.
```

Alternative future approaches:

- Mean pooling over non-padding tokens.
- Attention pooling.
- Concatenating `<BOS>` pooling with mean pooling.

The first model should keep pooling simple and auditable.

## Output Heads

The first model should use a shared transformer encoder with separate classification heads.

```text
pooled representation
  -> sentiment head
  -> emotion head
  -> topic head
```

Each head should be a small linear classifier, optionally with dropout before the final projection.

### Sentiment Head

Task:

```text
single-label classification
```

Initial labels:

- `Positive`
- `Negative`
- `Neutral`
- `Mixed`

Output shape:

```text
batch_size x 4
```

### Emotion Head

Task:

```text
single-label classification for the primary emotion
```

Initial labels:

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

Output shape:

```text
batch_size x 17
```

Future datasets may support multi-label emotion classification, but the first model should predict one primary emotion.

### Topic Head

Task:

```text
single-label classification
```

Initial broad topics:

- `healthcare`
- `education`
- `transport`
- `public_services`
- `government_schemes`
- `general`

Output shape:

```text
batch_size x 6
```

Future canonical datasets may distinguish broad consultation domain from detailed topic labels.

## Model Size

Recommended first model size:

```text
small local transformer encoder
```

Approximate configuration:

| Component | Planned size |
| --- | ---: |
| Vocabulary | Current generated vocabulary or future 8k to 16k vocabulary |
| Max sequence length | `128` |
| Hidden size | `128` |
| Encoder layers | `2` |
| Attention heads | `4` |
| Feed-forward size | `256` |
| Classification heads | 3 |

With the current small generated vocabulary, this model would be very small. With an 8k to 16k vocabulary, it should still be suitable for CPU or modest local GPU experimentation.

The first implementation should avoid large pretrained-model assumptions unless a future phase explicitly approves them.

## Loss Functions

Each output head should use a supervised classification loss.

Recommended losses:

| Head | Loss |
| --- | --- |
| Sentiment | Cross-entropy loss |
| Emotion | Cross-entropy loss |
| Topic | Cross-entropy loss |

Total loss:

```text
total_loss = sentiment_loss + emotion_loss + topic_loss
```

Future weighting may be useful if one task dominates learning or has weaker labels:

```text
total_loss = w_sentiment * sentiment_loss + w_emotion * emotion_loss + w_topic * topic_loss
```

Initial weights should be:

```text
w_sentiment = 1.0
w_emotion = 1.0
w_topic = 1.0
```

Class weighting may be considered later if label imbalance is significant.

## Evaluation Metrics

Evaluation should report metrics for each output head separately.

Recommended metrics:

- Accuracy.
- Macro precision.
- Macro recall.
- Macro F1.
- Per-class precision, recall, and F1.
- Confusion matrix.
- Support count per class.

Macro F1 is especially important because public consultation datasets may be imbalanced.

For the multi-task model, report:

- Sentiment metrics.
- Emotion metrics.
- Topic metrics.
- Exact-match rate across all three heads as an optional strict metric.

Qualitative error analysis should review examples where:

- Sentiment is confused between `Mixed` and `Negative`.
- Emotion is confused between `concern`, `frustration`, and `disappointment`.
- Topic labels are confused when comments mention multiple public services.

## Training Limitations

The first architecture has important limitations:

- The Phase 4 sample dataset is too small for meaningful model training.
- Synthetic or small sample data may not represent real consultation language.
- Class imbalance can distort accuracy.
- The model may overfit quickly on small local datasets.
- Emotion labels are subjective and may need review or adjudication, especially the distinction between `none` and `neutral`.
- Topic labels in the compact sample are broad domains plus `general`, not fine-grained policy topics.
- Long comments may lose information if truncated at 128 tokens.
- The tokenizer vocabulary is early and may need rebuilding after larger cleaned datasets exist.
- Local/offline training limits model size and hyperparameter search.

The first training phase should be treated as an engineering validation exercise, not a production-quality model.

## Future Implementation Boundaries

When model implementation begins in a later phase, it should remain isolated in the AI layer. It should not introduce FastAPI, React, Supabase, or deployment code unless those phases are explicitly approved.

Expected future implementation areas may include:

```text
ai/src/consultlm_ai/
ai/tests/
```

Phase 10 implements this architecture in `ai/src/consultlm_ai/model.py`. See [Model Implementation](model-implementation.md) for implementation details.

## Out of Scope

The following were explicitly out of scope for Phase 9 and remain outside the Phase 10 architecture implementation unless a later phase approves them:

- Training loop implementation.
- Inference implementation.
- Dataset encoding pipeline.
- FastAPI routes.
- React UI.
- Supabase integration.
