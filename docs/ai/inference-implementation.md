# Inference Implementation

This document describes the Phase 13 local inference implementation.

Phase 13 implements only local command-line inference. It does not add FastAPI, React, Supabase, deployment, or serving integration code.

## Implemented Module

Inference code lives in:

```text
ai/src/consultlm_ai/inference.py
```

The module provides:

- checkpoint loading from `model_checkpoint.pt`
- tokenizer vocabulary loading
- tokenizer metadata loading
- single-comment encoding
- model prediction
- sentiment, emotion, and topic label decoding
- downstream decision-support fields are generated outside the model by `apps/api/app/recommendation.py`
- JSON output from a command-line interface

## Inputs

The command accepts one consultation comment:

```text
--comment "The clinic service is reliable."
```

Default artifact paths:

```text
ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
ai/tokenizer/vocab.json
ai/tokenizer/vocabulary_metadata.json
```

You can override the checkpoint path with:

```text
--checkpoint-path path/to/model_checkpoint.pt
```

## Prediction Output

The CLI prints JSON:

```json
{
  "comment": "The clinic service is reliable.",
  "sentiment": "Positive",
  "emotion": "trust",
  "topic": "healthcare",
  "checkpoint_path": "ai/experiments/phase12_training/local-training-run/model_checkpoint.pt"
}
```

Actual labels depend on the trained checkpoint.

## Running Local Inference

From the repository root:

```powershell
$env:PYTHONPATH='ai/src'; python -m consultlm_ai.inference --comment "The clinic service is reliable." --checkpoint-path ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
```

With the timestamped run discovered during Phase 12:

```powershell
$env:PYTHONPATH='ai/src'; python -m consultlm_ai.inference --comment "The clinic service is reliable." --checkpoint-path ai/experiments/phase12_training/clm-train-20260702-085631/model_checkpoint.pt
```

PyTorch must be installed in the active Python environment.

## Tests

Inference tests live in:

```text
ai/tests/test_inference.py
```

They cover:

- local training of a tiny checkpoint for test setup
- prediction output containing sentiment, emotion, and topic
- missing checkpoint error handling

The tests are skipped automatically when PyTorch is unavailable.

## Out of Scope

The following are intentionally not implemented in Phase 13:

- FastAPI routes.
- React UI.
- Supabase integration.
- Deployment code.
- Web service inference.
- Batch inference.
- Model monitoring.
