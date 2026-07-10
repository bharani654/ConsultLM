"""Railway-compatible ASGI server entrypoint."""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path


CHECKPOINT_PATH = Path("ai/experiments/phase12_training/local-training-run/model_checkpoint.pt")
TOKENIZER_METADATA_PATH = Path("ai/tokenizer/vocabulary_metadata.json")


def configure_import_paths() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    ai_src = repo_root / "ai" / "src"
    for path in (repo_root, ai_src):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)


def print_startup_debug() -> None:
    absolute_checkpoint_path = (Path.cwd() / CHECKPOINT_PATH).resolve()
    absolute_tokenizer_metadata_path = (Path.cwd() / TOKENIZER_METADATA_PATH).resolve()
    print(f"Startup debug: current working directory={Path.cwd()}", flush=True)
    print(f"Startup debug: checkpoint exists={absolute_checkpoint_path.exists()}", flush=True)
    print(f"Startup debug: absolute checkpoint path={absolute_checkpoint_path}", flush=True)
    print_checkpoint_metadata(absolute_checkpoint_path)
    print_tokenizer_metadata(absolute_tokenizer_metadata_path)


def print_checkpoint_metadata(checkpoint_path: Path) -> None:
    if not checkpoint_path.exists():
        print("Startup debug: checkpoint metadata unavailable=missing file", flush=True)
        return

    modified_at = datetime.fromtimestamp(checkpoint_path.stat().st_mtime, tz=timezone.utc)
    print(f"Startup debug: checkpoint modified utc={modified_at.isoformat()}", flush=True)
    print(f"Startup debug: checkpoint size bytes={checkpoint_path.stat().st_size}", flush=True)

    try:
        import torch

        checkpoint = torch.load(checkpoint_path, map_location="cpu")
        model_config = checkpoint.get("model_config", {})
        training_config = checkpoint.get("training_config", {})
        label_mappings = checkpoint.get("label_mappings", {})
        emotion_labels = list(label_mappings.get("emotion", {}).keys())
        topic_labels = list(label_mappings.get("topic", {}).keys())
        print(f"Startup debug: checkpoint run_id={checkpoint.get('run_id')}", flush=True)
        print(f"Startup debug: checkpoint dataset path={training_config.get('dataset_path')}", flush=True)
        print(f"Startup debug: checkpoint vocab size={model_config.get('vocab_size')}", flush=True)
        print(f"Startup debug: checkpoint emotion label count={model_config.get('num_emotion_labels')}", flush=True)
        print(f"Startup debug: checkpoint topic label count={model_config.get('num_topic_labels')}", flush=True)
        print(f"Startup debug: checkpoint emotion labels={emotion_labels}", flush=True)
        print(f"Startup debug: checkpoint topic labels={topic_labels}", flush=True)
    except Exception as exc:
        print(f"Startup debug: checkpoint metadata load failed={type(exc).__name__}: {exc}", flush=True)


def print_tokenizer_metadata(metadata_path: Path) -> None:
    if not metadata_path.exists():
        print("Startup debug: tokenizer metadata unavailable=missing file", flush=True)
        return

    try:
        import json

        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        print(f"Startup debug: tokenizer dataset path={metadata.get('dataset_path')}", flush=True)
        print(f"Startup debug: tokenizer created_at={metadata.get('created_at')}", flush=True)
        print(f"Startup debug: tokenizer vocabulary size={metadata.get('vocabulary_size')}", flush=True)
    except Exception as exc:
        print(f"Startup debug: tokenizer metadata load failed={type(exc).__name__}: {exc}", flush=True)


def main() -> None:
    configure_import_paths()
    print_startup_debug()

    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))
    uvicorn.run("apps.api.app.main:app", host=host, port=port)


if __name__ == "__main__":
    main()
