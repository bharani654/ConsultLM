"""Training pipeline for the ConsultLM multi-task transformer.

This module implements Phase 12 training only. It does not include inference serving,
FastAPI, React, Supabase, deployment, or application integration code.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Literal

import torch
from torch import Tensor, nn
from torch.optim import AdamW
from torch.utils.data import DataLoader, Dataset

from consultlm_ai.model import (
    EMOTION_LABELS,
    SENTIMENT_LABELS,
    TOPIC_LABELS,
    ConsultLMModelConfig,
    ConsultLMTransformer,
)
from consultlm_ai.tokenizer import ConsultLMTokenizer, normalize_text


SENTIMENT_TO_ID = {label: index for index, label in enumerate(SENTIMENT_LABELS)}
EMOTION_TO_ID = {label: index for index, label in enumerate(EMOTION_LABELS)}
TOPIC_TO_ID = {label: index for index, label in enumerate(TOPIC_LABELS)}


@dataclass(frozen=True)
class TrainingConfig:
    dataset_path: Path = Path("ai/data/raw/consultation_comments_sample_100.csv")
    vocab_path: Path = Path("ai/tokenizer/vocab.json")
    tokenizer_metadata_path: Path = Path("ai/tokenizer/vocabulary_metadata.json")
    output_dir: Path = Path("ai/experiments/phase12_training")
    run_id: str | None = None
    seed: int = 42
    validation_ratio: float = 0.15
    test_ratio: float = 0.15
    batch_size: int = 16
    epochs: int = 3
    learning_rate: float = 3e-4
    weight_decay: float = 0.01
    max_grad_norm: float = 1.0
    max_sequence_length: int = 128
    device: str = "auto"
    hidden_size: int = 128
    num_transformer_layers: int = 2
    num_attention_heads: int = 4
    feedforward_size: int = 256
    dropout: float = 0.10
    sentiment_loss_weight: float = 1.0
    emotion_loss_weight: float = 1.0
    topic_loss_weight: float = 1.0


@dataclass(frozen=True)
class ConsultationRecord:
    record_id: str
    comment: str
    sentiment: str
    emotion: str
    topic: str


TaskName = Literal["sentiment", "emotion", "topic"]


@dataclass(frozen=True)
class EvaluationResult:
    metrics: dict[str, object]
    predictions: list[dict[str, str]]


TASK_LABELS: dict[TaskName, tuple[str, ...]] = {
    "sentiment": SENTIMENT_LABELS,
    "emotion": EMOTION_LABELS,
    "topic": TOPIC_LABELS,
}

TASK_LABEL_FIELDS: dict[TaskName, str] = {
    "sentiment": "sentiment_labels",
    "emotion": "emotion_labels",
    "topic": "topic_labels",
}


class ConsultationDataset(Dataset):
    """PyTorch dataset for encoded consultation comments."""

    def __init__(
        self,
        records: list[ConsultationRecord],
        tokenizer: ConsultLMTokenizer,
        max_sequence_length: int,
    ) -> None:
        self.records = records
        self.tokenizer = tokenizer
        self.max_sequence_length = max_sequence_length

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, index: int) -> dict[str, Tensor | str]:
        record = self.records[index]
        input_ids = self.tokenizer.encode(
            record.comment,
            add_special_tokens=True,
            pad_to_max_length=True,
        )
        input_ids = input_ids[: self.max_sequence_length]
        if len(input_ids) < self.max_sequence_length:
            input_ids.extend([self.tokenizer.pad_token_id] * (self.max_sequence_length - len(input_ids)))

        attention_mask = [0 if token_id == self.tokenizer.pad_token_id else 1 for token_id in input_ids]

        return {
            "record_id": record.record_id,
            "comment": record.comment,
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "sentiment_labels": torch.tensor(SENTIMENT_TO_ID[record.sentiment], dtype=torch.long),
            "emotion_labels": torch.tensor(EMOTION_TO_ID[record.emotion], dtype=torch.long),
            "topic_labels": torch.tensor(TOPIC_TO_ID[record.topic], dtype=torch.long),
        }


def load_sample_dataset(csv_path: Path) -> list[ConsultationRecord]:
    """Load Phase 4 sample dataset rows for Phase 12 training."""
    records: list[ConsultationRecord] = []
    with csv_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {"id", "comment", "sentiment", "emotion", "topic"}
        missing_columns = required_columns.difference(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(f"Dataset is missing required columns: {sorted(missing_columns)}")

        for row in reader:
            comment = normalize_text(row["comment"])
            if not comment:
                continue
            record = ConsultationRecord(
                record_id=row["id"].strip(),
                comment=comment,
                sentiment=row["sentiment"].strip(),
                emotion=row["emotion"].strip(),
                topic=row["topic"].strip(),
            )
            validate_record_labels(record)
            records.append(record)

    if not records:
        raise ValueError("Dataset did not contain any trainable records")
    return records


def validate_record_labels(record: ConsultationRecord) -> None:
    if record.sentiment not in SENTIMENT_TO_ID:
        raise ValueError(f"Invalid sentiment label for {record.record_id}: {record.sentiment}")
    if record.emotion not in EMOTION_TO_ID:
        raise ValueError(f"Invalid emotion label for {record.record_id}: {record.emotion}")
    if record.topic not in TOPIC_TO_ID:
        raise ValueError(f"Invalid topic label for {record.record_id}: {record.topic}")


def split_records(
    records: list[ConsultationRecord],
    validation_ratio: float,
    test_ratio: float,
    seed: int,
) -> tuple[list[ConsultationRecord], list[ConsultationRecord], list[ConsultationRecord]]:
    if not 0.0 < validation_ratio < 1.0:
        raise ValueError("validation_ratio must be between 0 and 1")
    if not 0.0 < test_ratio < 1.0:
        raise ValueError("test_ratio must be between 0 and 1")
    if validation_ratio + test_ratio >= 1.0:
        raise ValueError("validation_ratio and test_ratio must leave records for training")
    shuffled = list(records)
    random.Random(seed).shuffle(shuffled)
    validation_count = max(1, int(round(len(shuffled) * validation_ratio)))
    test_count = max(1, int(round(len(shuffled) * test_ratio)))
    validation_records = shuffled[:validation_count]
    test_records = shuffled[validation_count : validation_count + test_count]
    train_records = shuffled[validation_count + test_count :]
    if not train_records:
        raise ValueError("Training split is empty")
    return train_records, validation_records, test_records


def create_dataloaders(
    train_records: list[ConsultationRecord],
    validation_records: list[ConsultationRecord],
    test_records: list[ConsultationRecord],
    tokenizer: ConsultLMTokenizer,
    config: TrainingConfig,
) -> tuple[DataLoader, DataLoader, DataLoader]:
    train_dataset = ConsultationDataset(train_records, tokenizer, config.max_sequence_length)
    validation_dataset = ConsultationDataset(validation_records, tokenizer, config.max_sequence_length)
    test_dataset = ConsultationDataset(test_records, tokenizer, config.max_sequence_length)
    train_loader = DataLoader(train_dataset, batch_size=config.batch_size, shuffle=True)
    validation_loader = DataLoader(validation_dataset, batch_size=config.batch_size, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=config.batch_size, shuffle=False)
    return train_loader, validation_loader, test_loader


def choose_device(requested_device: str) -> torch.device:
    if requested_device == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(requested_device)


def compute_multitask_loss(
    outputs: dict[str, Tensor],
    batch: dict[str, Tensor],
    loss_fn: nn.Module,
    config: TrainingConfig,
) -> tuple[Tensor, dict[str, float]]:
    sentiment_loss = loss_fn(outputs["sentiment_logits"], batch["sentiment_labels"])
    emotion_loss = loss_fn(outputs["emotion_logits"], batch["emotion_labels"])
    topic_loss = loss_fn(outputs["topic_logits"], batch["topic_labels"])
    total_loss = (
        config.sentiment_loss_weight * sentiment_loss
        + config.emotion_loss_weight * emotion_loss
        + config.topic_loss_weight * topic_loss
    )
    return total_loss, {
        "sentiment_loss": float(sentiment_loss.detach().cpu()),
        "emotion_loss": float(emotion_loss.detach().cpu()),
        "topic_loss": float(topic_loss.detach().cpu()),
        "total_loss": float(total_loss.detach().cpu()),
    }


def move_batch_to_device(batch: dict[str, Tensor | list[str]], device: torch.device) -> dict[str, Tensor]:
    return {
        key: value.to(device)
        for key, value in batch.items()
        if key != "record_id" and isinstance(value, Tensor)
    }


def train_one_epoch(
    model: ConsultLMTransformer,
    data_loader: DataLoader,
    optimizer: AdamW,
    loss_fn: nn.Module,
    config: TrainingConfig,
    device: torch.device,
) -> dict[str, float]:
    model.train()
    totals = {"total_loss": 0.0, "sentiment_loss": 0.0, "emotion_loss": 0.0, "topic_loss": 0.0}
    batch_count = 0

    for raw_batch in data_loader:
        batch = move_batch_to_device(raw_batch, device)
        optimizer.zero_grad(set_to_none=True)
        outputs = model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
        loss, loss_parts = compute_multitask_loss(outputs, batch, loss_fn, config)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), config.max_grad_norm)
        optimizer.step()

        for key in totals:
            totals[key] += loss_parts[key]
        batch_count += 1

    return {key: value / max(batch_count, 1) for key, value in totals.items()}


@torch.no_grad()
def evaluate(
    model: ConsultLMTransformer,
    data_loader: DataLoader,
    loss_fn: nn.Module,
    config: TrainingConfig,
    device: torch.device,
) -> EvaluationResult:
    model.eval()
    totals = {"total_loss": 0.0, "sentiment_loss": 0.0, "emotion_loss": 0.0, "topic_loss": 0.0}
    correct = {"sentiment": 0, "emotion": 0, "topic": 0}
    confusion_matrices: dict[TaskName, list[list[int]]] = {
        task: [[0 for _ in labels] for _ in labels] for task, labels in TASK_LABELS.items()
    }
    predictions: list[dict[str, str]] = []
    total_examples = 0
    batch_count = 0

    for raw_batch in data_loader:
        batch = move_batch_to_device(raw_batch, device)
        outputs = model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
        _, loss_parts = compute_multitask_loss(outputs, batch, loss_fn, config)

        sentiment_predictions = outputs["sentiment_logits"].argmax(dim=-1)
        emotion_predictions = outputs["emotion_logits"].argmax(dim=-1)
        topic_predictions = outputs["topic_logits"].argmax(dim=-1)

        correct["sentiment"] += int((sentiment_predictions == batch["sentiment_labels"]).sum().cpu())
        correct["emotion"] += int((emotion_predictions == batch["emotion_labels"]).sum().cpu())
        correct["topic"] += int((topic_predictions == batch["topic_labels"]).sum().cpu())
        total_examples += int(batch["input_ids"].shape[0])
        batch_predictions = {
            "sentiment": sentiment_predictions.cpu().tolist(),
            "emotion": emotion_predictions.cpu().tolist(),
            "topic": topic_predictions.cpu().tolist(),
        }
        record_ids = list(raw_batch["record_id"])
        for row_index, record_id in enumerate(record_ids):
            prediction_row = {"record_id": str(record_id)}
            prediction_row["comment"] = str(self_record_comment(raw_batch, row_index))
            for task, labels in TASK_LABELS.items():
                true_index = int(batch[TASK_LABEL_FIELDS[task]][row_index].cpu())
                predicted_index = int(batch_predictions[task][row_index])
                confusion_matrices[task][true_index][predicted_index] += 1
                prediction_row[f"true_{task}"] = labels[true_index]
                prediction_row[f"predicted_{task}"] = labels[predicted_index]
            predictions.append(prediction_row)
        for key in totals:
            totals[key] += loss_parts[key]
        batch_count += 1

    metrics: dict[str, object] = {key: value / max(batch_count, 1) for key, value in totals.items()}
    metrics.update(
        {
            "sentiment_accuracy": correct["sentiment"] / max(total_examples, 1),
            "emotion_accuracy": correct["emotion"] / max(total_examples, 1),
            "topic_accuracy": correct["topic"] / max(total_examples, 1),
        }
    )
    for task, labels in TASK_LABELS.items():
        task_metrics = compute_classification_metrics(confusion_matrices[task], labels)
        metrics[f"{task}_macro_precision"] = task_metrics["macro_precision"]
        metrics[f"{task}_macro_recall"] = task_metrics["macro_recall"]
        metrics[f"{task}_macro_f1"] = task_metrics["macro_f1"]
        metrics[f"{task}_per_class"] = task_metrics["per_class"]
        metrics[f"{task}_confusion_matrix"] = {
            "labels": list(labels),
            "matrix": confusion_matrices[task],
        }
    return EvaluationResult(metrics=metrics, predictions=predictions)


def compute_classification_metrics(
    confusion_matrix: list[list[int]],
    labels: tuple[str, ...],
) -> dict[str, object]:
    per_class: dict[str, dict[str, float | int]] = {}
    precisions: list[float] = []
    recalls: list[float] = []
    f1_scores: list[float] = []

    for index, label in enumerate(labels):
        true_positive = confusion_matrix[index][index]
        false_positive = sum(row[index] for row in confusion_matrix) - true_positive
        false_negative = sum(confusion_matrix[index]) - true_positive
        precision = safe_divide(true_positive, true_positive + false_positive)
        recall = safe_divide(true_positive, true_positive + false_negative)
        f1_score = safe_divide(2 * precision * recall, precision + recall)
        support = sum(confusion_matrix[index])
        accuracy = recall
        per_class[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1_score,
            "accuracy": accuracy,
            "support": support,
        }
        precisions.append(precision)
        recalls.append(recall)
        f1_scores.append(f1_score)

    return {
        "macro_precision": sum(precisions) / len(precisions),
        "macro_recall": sum(recalls) / len(recalls),
        "macro_f1": sum(f1_scores) / len(f1_scores),
        "per_class": per_class,
    }


def safe_divide(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def strip_detailed_evaluation_metrics(metrics: dict[str, object]) -> dict[str, object]:
    return {
        key: value
        for key, value in metrics.items()
        if not key.endswith("_per_class") and not key.endswith("_confusion_matrix")
    }


def train(config: TrainingConfig) -> dict[str, object]:
    set_seed(config.seed)
    run_id = config.run_id or make_run_id()
    run_dir = config.output_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    tokenizer = ConsultLMTokenizer.from_files(config.vocab_path, config.tokenizer_metadata_path)
    records = load_sample_dataset(config.dataset_path)
    train_records, validation_records, test_records = split_records(
        records,
        config.validation_ratio,
        config.test_ratio,
        config.seed,
    )
    train_loader, validation_loader, test_loader = create_dataloaders(
        train_records,
        validation_records,
        test_records,
        tokenizer,
        config,
    )

    device = choose_device(config.device)
    model_config = ConsultLMModelConfig(
        vocab_size=len(tokenizer.vocab),
        max_sequence_length=config.max_sequence_length,
        hidden_size=config.hidden_size,
        num_transformer_layers=config.num_transformer_layers,
        num_attention_heads=config.num_attention_heads,
        feedforward_size=config.feedforward_size,
        dropout=config.dropout,
        pad_token_id=tokenizer.pad_token_id,
    )
    model = ConsultLMTransformer(model_config).to(device)
    optimizer = AdamW(model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay)
    loss_fn = nn.CrossEntropyLoss()

    epoch_metrics: list[dict[str, object]] = []
    for epoch in range(1, config.epochs + 1):
        train_metrics = train_one_epoch(model, train_loader, optimizer, loss_fn, config, device)
        validation_metrics = evaluate(model, validation_loader, loss_fn, config, device)
        epoch_metrics.append(
            {
                "epoch": epoch,
                "train": train_metrics,
                "validation": strip_detailed_evaluation_metrics(validation_metrics.metrics),
            }
        )
    final_validation = evaluate(model, validation_loader, loss_fn, config, device)
    test_evaluation = evaluate(model, test_loader, loss_fn, config, device)

    checkpoint_path = run_dir / "model_checkpoint.pt"
    torch.save(
        {
            "run_id": run_id,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "model_config": asdict(model_config),
            "training_config": serialize_training_config(config),
            "label_mappings": {
                "sentiment": SENTIMENT_TO_ID,
                "emotion": EMOTION_TO_ID,
                "topic": TOPIC_TO_ID,
            },
            "metrics": epoch_metrics,
        },
        checkpoint_path,
    )

    metrics_payload: dict[str, object] = {
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "checkpoint_path": str(checkpoint_path),
        "train_size": len(train_records),
        "validation_size": len(validation_records),
        "test_size": len(test_records),
        "epochs": epoch_metrics,
        "final_validation": final_validation.metrics,
        "test": test_evaluation.metrics,
    }
    metrics_path = run_dir / "training_metrics.json"
    write_json(metrics_path, metrics_payload)
    write_evaluation_artifacts(run_dir, "validation", final_validation)
    write_evaluation_artifacts(run_dir, "test", test_evaluation)
    write_json(
        run_dir / "evaluation_summary.json",
        {
            "run_id": run_id,
            "created_at": metrics_payload["created_at"],
            "dataset_path": str(config.dataset_path),
            "train_size": len(train_records),
            "validation_size": len(validation_records),
            "test_size": len(test_records),
            "validation": final_validation.metrics,
            "test": test_evaluation.metrics,
        },
    )
    write_json(run_dir / "training_config.json", serialize_training_config(config))
    return metrics_payload


def write_evaluation_artifacts(
    run_dir: Path,
    split_name: str,
    evaluation: EvaluationResult,
) -> None:
    write_predictions_csv(run_dir / f"{split_name}_predictions.csv", evaluation.predictions)
    write_misclassified_csv(run_dir / f"{split_name}_misclassified_examples.csv", evaluation.predictions)
    for task, labels in TASK_LABELS.items():
        confusion_matrix = evaluation.metrics[f"{task}_confusion_matrix"]
        if not isinstance(confusion_matrix, dict):
            raise TypeError(f"Invalid confusion matrix for {task}")
        write_confusion_matrix_csv(
            run_dir / f"{split_name}_confusion_matrix_{task}.csv",
            labels,
            confusion_matrix["matrix"],
        )
        per_class = evaluation.metrics[f"{task}_per_class"]
        if not isinstance(per_class, dict):
            raise TypeError(f"Invalid per-class metrics for {task}")
        write_classification_report_csv(
            run_dir / f"{split_name}_classification_report_{task}.csv",
            per_class,
        )


def write_predictions_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fieldnames = [
        "record_id",
        "comment",
        "true_sentiment",
        "predicted_sentiment",
        "true_emotion",
        "predicted_emotion",
        "true_topic",
        "predicted_topic",
    ]
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_misclassified_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fieldnames = [
        "record_id",
        "comment",
        "task",
        "true_label",
        "predicted_label",
    ]
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            for task in TASK_LABELS:
                true_label = row[f"true_{task}"]
                predicted_label = row[f"predicted_{task}"]
                if true_label != predicted_label:
                    writer.writerow(
                        {
                            "record_id": row["record_id"],
                            "comment": row["comment"],
                            "task": task,
                            "true_label": true_label,
                            "predicted_label": predicted_label,
                        }
                    )


def self_record_comment(raw_batch: object, row_index: int) -> str:
    if isinstance(raw_batch, dict) and "comment" in raw_batch:
        return list(raw_batch["comment"])[row_index]
    return ""


def write_confusion_matrix_csv(
    path: Path,
    labels: tuple[str, ...],
    matrix: object,
) -> None:
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["actual\\predicted", *labels])
        for label, row in zip(labels, matrix):
            writer.writerow([label, *row])


def write_classification_report_csv(path: Path, per_class: dict[object, object]) -> None:
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["label", "precision", "recall", "f1", "accuracy", "support"])
        writer.writeheader()
        for label, metrics in per_class.items():
            if not isinstance(metrics, dict):
                raise TypeError(f"Invalid classification report row for {label}")
            writer.writerow(
                {
                    "label": label,
                    "precision": metrics["precision"],
                    "recall": metrics["recall"],
                    "f1": metrics["f1"],
                    "accuracy": metrics["accuracy"],
                    "support": metrics["support"],
                }
            )


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def make_run_id() -> str:
    return "clm-train-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def serialize_training_config(config: TrainingConfig) -> dict[str, object]:
    payload = asdict(config)
    for key, value in payload.items():
        if isinstance(value, Path):
            payload[key] = str(value)
    return payload


def write_json(path: Path, payload: object) -> None:
    with path.open("w", encoding="utf-8") as json_file:
        json.dump(payload, json_file, indent=2)
        json_file.write("\n")


def parse_args(argv: Iterable[str] | None = None) -> TrainingConfig:
    parser = argparse.ArgumentParser(description="Train the ConsultLM multi-task transformer.")
    parser.add_argument("--dataset-path", type=Path, default=TrainingConfig.dataset_path)
    parser.add_argument("--vocab-path", type=Path, default=TrainingConfig.vocab_path)
    parser.add_argument(
        "--tokenizer-metadata-path",
        type=Path,
        default=TrainingConfig.tokenizer_metadata_path,
    )
    parser.add_argument("--output-dir", type=Path, default=TrainingConfig.output_dir)
    parser.add_argument("--run-id", type=str, default=None)
    parser.add_argument("--seed", type=int, default=TrainingConfig.seed)
    parser.add_argument("--validation-ratio", type=float, default=TrainingConfig.validation_ratio)
    parser.add_argument("--test-ratio", type=float, default=TrainingConfig.test_ratio)
    parser.add_argument("--batch-size", type=int, default=TrainingConfig.batch_size)
    parser.add_argument("--epochs", type=int, default=TrainingConfig.epochs)
    parser.add_argument("--learning-rate", type=float, default=TrainingConfig.learning_rate)
    parser.add_argument("--weight-decay", type=float, default=TrainingConfig.weight_decay)
    parser.add_argument("--max-grad-norm", type=float, default=TrainingConfig.max_grad_norm)
    parser.add_argument("--device", type=str, default=TrainingConfig.device)
    args = parser.parse_args(argv)

    return TrainingConfig(
        dataset_path=args.dataset_path,
        vocab_path=args.vocab_path,
        tokenizer_metadata_path=args.tokenizer_metadata_path,
        output_dir=args.output_dir,
        run_id=args.run_id,
        seed=args.seed,
        validation_ratio=args.validation_ratio,
        test_ratio=args.test_ratio,
        batch_size=args.batch_size,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        max_grad_norm=args.max_grad_norm,
        device=args.device,
    )


def main() -> None:
    train(parse_args())


if __name__ == "__main__":
    main()
