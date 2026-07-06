"""Local inference for ConsultLM checkpoints.

This module implements only local command-line inference. It does not create
FastAPI, React, Supabase, deployment, or serving integration code.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import torch
from torch import Tensor

from consultlm_ai.model import ConsultLMModelConfig, ConsultLMTransformer
from consultlm_ai.tokenizer import ConsultLMTokenizer


DEFAULT_CHECKPOINT_PATH = Path(
    "ai/experiments/phase12_training/local-training-run/model_checkpoint.pt"
)
DEFAULT_VOCAB_PATH = Path("ai/tokenizer/vocab.json")
DEFAULT_TOKENIZER_METADATA_PATH = Path("ai/tokenizer/vocabulary_metadata.json")


def load_checkpoint(checkpoint_path: Path, device: torch.device) -> dict[str, object]:
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")
    return torch.load(checkpoint_path, map_location=device)


def load_model_from_checkpoint(
    checkpoint_path: Path,
    device: torch.device,
) -> tuple[ConsultLMTransformer, dict[str, dict[str, int]]]:
    checkpoint = load_checkpoint(checkpoint_path, device)
    model_config = ConsultLMModelConfig(**checkpoint["model_config"])
    model = ConsultLMTransformer(model_config)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()
    return model, checkpoint["label_mappings"]


def encode_comment(
    tokenizer: ConsultLMTokenizer,
    comment: str,
    max_sequence_length: int,
    device: torch.device,
) -> tuple[Tensor, Tensor]:
    token_ids = tokenizer.encode(comment, add_special_tokens=True, pad_to_max_length=True)
    token_ids = token_ids[:max_sequence_length]
    if len(token_ids) < max_sequence_length:
        token_ids.extend([tokenizer.pad_token_id] * (max_sequence_length - len(token_ids)))
    attention_mask = [0 if token_id == tokenizer.pad_token_id else 1 for token_id in token_ids]
    return (
        torch.tensor([token_ids], dtype=torch.long, device=device),
        torch.tensor([attention_mask], dtype=torch.long, device=device),
    )


def invert_mapping(mapping: dict[str, int]) -> dict[int, str]:
    return {int(label_id): label for label, label_id in mapping.items()}


@torch.no_grad()
def predict(
    comment: str,
    checkpoint_path: Path = DEFAULT_CHECKPOINT_PATH,
    vocab_path: Path = DEFAULT_VOCAB_PATH,
    tokenizer_metadata_path: Path = DEFAULT_TOKENIZER_METADATA_PATH,
    device_name: str = "auto",
) -> dict[str, object]:
    device = choose_device(device_name)
    tokenizer = ConsultLMTokenizer.from_files(vocab_path, tokenizer_metadata_path)
    model, label_mappings = load_model_from_checkpoint(checkpoint_path, device)
    input_ids, attention_mask = encode_comment(
        tokenizer,
        comment,
        model.config.max_sequence_length,
        device,
    )
    outputs = model(input_ids=input_ids, attention_mask=attention_mask)

    sentiment_scores = torch.softmax(outputs["sentiment_logits"], dim=-1)
    emotion_scores = torch.softmax(outputs["emotion_logits"], dim=-1)
    topic_scores = torch.softmax(outputs["topic_logits"], dim=-1)

    sentiment_id = int(sentiment_scores.argmax(dim=-1).item())
    emotion_id = int(emotion_scores.argmax(dim=-1).item())
    topic_id = int(topic_scores.argmax(dim=-1).item())

    sentiment_labels = invert_mapping(label_mappings["sentiment"])
    emotion_labels = invert_mapping(label_mappings["emotion"])
    topic_labels = invert_mapping(label_mappings["topic"])

    return {
        "comment": comment,
        "sentiment": sentiment_labels[sentiment_id],
        "emotion": emotion_labels[emotion_id],
        "topic": topic_labels[topic_id],
        "confidence_scores": {
            "sentiment": float(sentiment_scores[0, sentiment_id].item()),
            "emotion": float(emotion_scores[0, emotion_id].item()),
            "topic": float(topic_scores[0, topic_id].item()),
        },
        "checkpoint_path": str(checkpoint_path),
    }


def choose_device(device_name: str) -> torch.device:
    if device_name == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device_name)


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run local ConsultLM inference for one comment.")
    parser.add_argument("--comment", required=True, help="One consultation comment to classify.")
    parser.add_argument("--checkpoint-path", type=Path, default=DEFAULT_CHECKPOINT_PATH)
    parser.add_argument("--vocab-path", type=Path, default=DEFAULT_VOCAB_PATH)
    parser.add_argument("--tokenizer-metadata-path", type=Path, default=DEFAULT_TOKENIZER_METADATA_PATH)
    parser.add_argument("--device", default="auto")
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    result = predict(
        comment=args.comment,
        checkpoint_path=args.checkpoint_path,
        vocab_path=args.vocab_path,
        tokenizer_metadata_path=args.tokenizer_metadata_path,
        device_name=args.device,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
