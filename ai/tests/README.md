# AI Tests

This folder is reserved for future AI-layer tests.

Future tests should cover dataset validation, preprocessing behavior, metrics, reproducibility, and model interface contracts.

Phase 8 adds basic tokenizer and vocabulary generation tests only.

Phase 10 adds model forward-pass tests for the PyTorch architecture. These tests require PyTorch to be installed in the active Python environment.

Phase 12 adds training pipeline tests. They require PyTorch and are skipped automatically when PyTorch is unavailable.

Phase 13 adds local inference tests. They require PyTorch and are skipped automatically when PyTorch is unavailable.
