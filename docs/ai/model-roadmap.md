# Model Roadmap

The AI layer should be built incrementally.

Planned sequence:

1. Dataset validation and review workflow.
2. Non-neural baseline sentiment classifier.
3. Tokenizer research and design documentation.
4. Small local neural model experiments.
5. Training pipeline with reproducible configuration.
6. Evaluation and error analysis.
7. Local inference integration through a stable application interface.

Phase 9 defines the first small transformer-based architecture in [Model Architecture](model-architecture.md).

Phase 10 implements that architecture only in [Model Implementation](model-implementation.md). Training, inference, API, frontend, database, and deployment code remain out of scope.

Phase 11 defines the training pipeline in [Training Pipeline Design](training-pipeline-design.md). It does not implement training, inference, API, frontend, database, or deployment code.

Phase 12 implements the local PyTorch training pipeline in [Training Implementation](training-implementation.md). Inference, API, frontend, database, and deployment code remain out of scope.

Phase 13 implements local command-line inference in [Inference Implementation](inference-implementation.md). API, frontend, database, and deployment code remain out of scope.

Phase 14 analyzes current model accuracy and improvement priorities in [Evaluation Analysis](evaluation-analysis.md). API, frontend, database, serving, and deployment code remain out of scope.
