"""Railway-compatible ASGI server entrypoint."""

from __future__ import annotations

import os
import sys
from pathlib import Path


CHECKPOINT_PATH = Path("ai/experiments/phase12_training/local-training-run/model_checkpoint.pt")


def configure_import_paths() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    ai_src = repo_root / "ai" / "src"
    for path in (repo_root, ai_src):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)


def print_startup_debug() -> None:
    absolute_checkpoint_path = (Path.cwd() / CHECKPOINT_PATH).resolve()
    print(f"Startup debug: current working directory={Path.cwd()}", flush=True)
    print(f"Startup debug: checkpoint exists={absolute_checkpoint_path.exists()}", flush=True)
    print(f"Startup debug: absolute checkpoint path={absolute_checkpoint_path}", flush=True)


def main() -> None:
    configure_import_paths()
    print_startup_debug()

    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))
    uvicorn.run("apps.api.app.main:app", host=host, port=port)


if __name__ == "__main__":
    main()
