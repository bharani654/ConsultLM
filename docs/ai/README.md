# AI Documentation

This folder documents dataset assumptions, labeling rules, model planning, and evaluation strategy.

No tokenizer, transformer, training, or inference implementation exists in Phase 2.

Phase 3 expands the dataset design documentation only. It does not add AI implementation code.

Phase 4 adds a small consultation comment sample dataset for dataset preparation.

Phase 5 defines the data cleaning and validation workflow. It does not add tokenizer, transformer, training, inference, FastAPI, React, or Supabase implementation.

Phase 6 defines the tokenizer design only. It does not add tokenizer code or any model, training, inference, API, frontend, or database implementation.

Phase 7 defines the vocabulary design only. It does not add tokenizer code, vocabulary generation code, model, training, inference, API, frontend, or database implementation.

Phase 8 implements only the tokenizer and vocabulary generation module. It does not add model, training, inference, FastAPI, React, or Supabase implementation.

Phase 9 defines the first model architecture only. It does not add model code, training code, inference code, FastAPI, React, or Supabase implementation.

Phase 10 implements only the PyTorch model architecture. It does not add training, inference API, FastAPI, React, Supabase, or deployment code.

Phase 11 defines the training pipeline design only. It does not add training code, inference code, FastAPI, React, Supabase, or deployment code.

Phase 12 implements only the local PyTorch training pipeline. It does not add inference API, FastAPI, React, Supabase, or deployment code.

Phase 13 implements only local command-line inference. It does not add FastAPI, React, Supabase, deployment, or serving integration code.

Phase 14 evaluates the current trained checkpoint and documents an accuracy improvement plan. It does not add FastAPI, React, Supabase, deployment, or serving code.

Dataset documentation:

- [Dataset Design](dataset-design.md)
- [Annotation Guidelines](annotation-guidelines.md)
- [Validation Rules](dataset-validation-rules.md)
- [Data Cleaning Strategy](data-cleaning-strategy.md)
- [Preprocessing Workflow](preprocessing-workflow.md)
- [Data Quality Checklist](data-quality-checklist.md)
- [Tokenizer Design](tokenizer-design.md)
- [Vocabulary Design](vocabulary-design.md)
- [Tokenizer Implementation](tokenizer-implementation.md)
- [Model Architecture](model-architecture.md)
- [Model Implementation](model-implementation.md)
- [Training Pipeline Design](training-pipeline-design.md)
- [Training Implementation](training-implementation.md)
- [Inference Implementation](inference-implementation.md)
- [Evaluation Analysis](evaluation-analysis.md)
- [Split Strategy](dataset-split-strategy.md)
- [Public Dataset References](public-datasets.md)
