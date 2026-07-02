"""Tokenizer and vocabulary generation utilities for ConsultLM.

This module implements only Phase 8 tokenizer and vocabulary behavior. It does not
contain model, training, inference, API, frontend, or database integration code.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


SPECIAL_TOKENS = ("<PAD>", "<UNK>", "<BOS>", "<EOS>")
DEFAULT_MAX_SEQUENCE_LENGTH = 128
DEFAULT_VOCAB_SIZE = 8000
DEFAULT_MIN_FREQUENCY = 2
WORD_END = "</w>"
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def normalize_text(text: str) -> str:
    """Apply conservative text normalization from the Phase 5 design."""
    normalized = unicodedata.normalize("NFC", text)
    normalized = normalized.replace("\u00a0", " ")
    normalized = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def pretokenize(text: str) -> list[str]:
    """Split text into words, numbers, and punctuation tokens."""
    return TOKEN_PATTERN.findall(normalize_text(text))


def read_comments_from_csv(csv_path: Path, comment_column: str = "comment") -> list[str]:
    """Read comment text from the Phase 4 consultation sample CSV."""
    with csv_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if comment_column not in (reader.fieldnames or []):
            raise ValueError(f"CSV is missing required column: {comment_column}")
        return [row[comment_column] for row in reader if normalize_text(row.get(comment_column, ""))]


def _initial_word_units(word: str) -> tuple[str, ...]:
    return tuple(word) + (WORD_END,)


def _get_pair_counts(words: Counter[tuple[str, ...]]) -> Counter[tuple[str, str]]:
    pair_counts: Counter[tuple[str, str]] = Counter()
    for units, count in words.items():
        for index in range(len(units) - 1):
            pair_counts[(units[index], units[index + 1])] += count
    return pair_counts


def _merge_pair(units: tuple[str, ...], pair: tuple[str, str]) -> tuple[str, ...]:
    merged: list[str] = []
    index = 0
    while index < len(units):
        if index < len(units) - 1 and units[index] == pair[0] and units[index + 1] == pair[1]:
            merged.append(units[index] + units[index + 1])
            index += 2
        else:
            merged.append(units[index])
            index += 1
    return tuple(merged)


def _apply_merges_to_word(word: str, merges: list[tuple[str, str]]) -> list[str]:
    units = _initial_word_units(word)
    for pair in merges:
        units = _merge_pair(units, pair)
    return [unit for unit in units if unit != WORD_END]


@dataclass(frozen=True)
class VocabularyArtifacts:
    vocab: dict[str, int]
    id_to_token: dict[str, str]
    metadata: dict[str, object]


class ConsultLMTokenizer:
    """A small BPE-style tokenizer for consultation comments."""

    def __init__(
        self,
        vocab: dict[str, int],
        merges: Iterable[Iterable[str]] | None = None,
        max_sequence_length: int = DEFAULT_MAX_SEQUENCE_LENGTH,
    ) -> None:
        self.vocab = dict(vocab)
        self.id_to_token = {token_id: token for token, token_id in self.vocab.items()}
        self.merges = [tuple(pair) for pair in (merges or [])]
        self.max_sequence_length = max_sequence_length
        self.pad_token_id = self.vocab["<PAD>"]
        self.unk_token_id = self.vocab["<UNK>"]
        self.bos_token_id = self.vocab["<BOS>"]
        self.eos_token_id = self.vocab["<EOS>"]

    @classmethod
    def from_files(cls, vocab_path: Path, metadata_path: Path) -> "ConsultLMTokenizer":
        with vocab_path.open("r", encoding="utf-8") as vocab_file:
            vocab = json.load(vocab_file)
        with metadata_path.open("r", encoding="utf-8") as metadata_file:
            metadata = json.load(metadata_file)
        return cls(
            vocab=vocab,
            merges=metadata.get("merges", []),
            max_sequence_length=int(metadata.get("max_sequence_length", DEFAULT_MAX_SEQUENCE_LENGTH)),
        )

    def tokenize(self, text: str) -> list[str]:
        tokens: list[str] = []
        for piece in pretokenize(text):
            if re.fullmatch(r"\w+", piece, re.UNICODE):
                tokens.extend(_apply_merges_to_word(piece, self.merges))
            else:
                tokens.append(piece)
        return tokens

    def encode(self, text: str, add_special_tokens: bool = True, pad_to_max_length: bool = False) -> list[int]:
        token_ids: list[int] = []
        if add_special_tokens:
            token_ids.append(self.bos_token_id)
        token_ids.extend(self.vocab.get(token, self.unk_token_id) for token in self.tokenize(text))
        if add_special_tokens:
            token_ids.append(self.eos_token_id)
        if len(token_ids) > self.max_sequence_length:
            token_ids = token_ids[: self.max_sequence_length]
            if add_special_tokens:
                token_ids[-1] = self.eos_token_id
        if pad_to_max_length and len(token_ids) < self.max_sequence_length:
            token_ids.extend([self.pad_token_id] * (self.max_sequence_length - len(token_ids)))
        return token_ids

    def decode(self, token_ids: Iterable[int], skip_special_tokens: bool = True) -> str:
        tokens: list[str] = []
        for token_id in token_ids:
            token = self.id_to_token.get(int(token_id), "<UNK>")
            if skip_special_tokens and token in SPECIAL_TOKENS:
                continue
            tokens.append(token)
        return _detokenize(tokens)


def _detokenize(tokens: Iterable[str]) -> str:
    text = ""
    for token in tokens:
        if token.endswith(WORD_END):
            text += token[: -len(WORD_END)] + " "
        elif re.fullmatch(r"[^\w\s]", token, re.UNICODE):
            text = text.rstrip() + token + " "
        else:
            text += token
    return normalize_text(text)


def build_vocabulary(
    comments: Iterable[str],
    vocab_size: int = DEFAULT_VOCAB_SIZE,
    min_frequency: int = DEFAULT_MIN_FREQUENCY,
    max_sequence_length: int = DEFAULT_MAX_SEQUENCE_LENGTH,
    dataset_path: str | None = None,
) -> VocabularyArtifacts:
    """Build a BPE-style vocabulary from consultation comment text."""
    word_counts: Counter[tuple[str, ...]] = Counter()
    punctuation_counts: Counter[str] = Counter()
    for comment in comments:
        for token in pretokenize(comment):
            if re.fullmatch(r"\w+", token, re.UNICODE):
                word_counts[_initial_word_units(token)] += 1
            else:
                punctuation_counts[token] += 1

    merges: list[tuple[str, str]] = []
    target_learned_tokens = max(vocab_size - len(SPECIAL_TOKENS), 0)
    while len(_collect_units(word_counts, punctuation_counts)) < target_learned_tokens:
        pair_counts = _get_pair_counts(word_counts)
        if not pair_counts:
            break
        best_pair, best_count = pair_counts.most_common(1)[0]
        if best_count < min_frequency:
            break
        merges.append(best_pair)
        updated_counts: Counter[tuple[str, ...]] = Counter()
        for units, count in word_counts.items():
            updated_counts[_merge_pair(units, best_pair)] += count
        word_counts = updated_counts

    token_counts = _collect_units(word_counts, punctuation_counts)
    learned_tokens = [
        token
        for token, count in sorted(token_counts.items(), key=lambda item: (-item[1], item[0]))
        if count >= min_frequency or token in punctuation_counts
    ]
    learned_tokens = learned_tokens[:target_learned_tokens]

    vocab: dict[str, int] = {token: index for index, token in enumerate(SPECIAL_TOKENS)}
    for token in learned_tokens:
        if token not in vocab:
            vocab[token] = len(vocab)

    id_to_token = {str(token_id): token for token, token_id in vocab.items()}
    metadata: dict[str, object] = {
        "vocabulary_version": "vocab-0.1.0",
        "tokenizer_type": "bpe_style_subword",
        "vocabulary_size": len(vocab),
        "requested_vocabulary_size": vocab_size,
        "minimum_frequency": min_frequency,
        "special_tokens": {token: vocab[token] for token in SPECIAL_TOKENS},
        "max_sequence_length": max_sequence_length,
        "dataset_path": dataset_path,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "text_column": "comment",
        "normalization": "NFC, trim, repeated whitespace collapsed",
        "merges": [list(pair) for pair in merges],
        "out_of_scope": [
            "model_code",
            "training_code",
            "inference_code",
            "fastapi",
            "react",
            "supabase",
        ],
    }
    return VocabularyArtifacts(vocab=vocab, id_to_token=id_to_token, metadata=metadata)


def _collect_units(
    word_counts: Counter[tuple[str, ...]], punctuation_counts: Counter[str]
) -> Counter[str]:
    token_counts: Counter[str] = Counter()
    for units, count in word_counts.items():
        for unit in units:
            if unit != WORD_END:
                token_counts[unit] += count
    token_counts.update(punctuation_counts)
    return token_counts


def save_vocabulary_artifacts(artifacts: VocabularyArtifacts, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_json(output_dir / "vocab.json", artifacts.vocab)
    _write_json(output_dir / "id_to_token.json", artifacts.id_to_token)
    _write_json(output_dir / "vocabulary_metadata.json", artifacts.metadata)


def _write_json(path: Path, payload: object) -> None:
    with path.open("w", encoding="utf-8") as json_file:
        json.dump(payload, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")


def build_from_dataset(
    dataset_path: Path,
    output_dir: Path,
    vocab_size: int = DEFAULT_VOCAB_SIZE,
    min_frequency: int = DEFAULT_MIN_FREQUENCY,
    max_sequence_length: int = DEFAULT_MAX_SEQUENCE_LENGTH,
) -> VocabularyArtifacts:
    comments = read_comments_from_csv(dataset_path)
    artifacts = build_vocabulary(
        comments,
        vocab_size=vocab_size,
        min_frequency=min_frequency,
        max_sequence_length=max_sequence_length,
        dataset_path=str(dataset_path),
    )
    save_vocabulary_artifacts(artifacts, output_dir)
    return artifacts


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ConsultLM tokenizer vocabulary artifacts.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("ai/data/raw/consultation_comments_sample_100.csv"),
        help="Path to the consultation comments CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("ai/tokenizer"),
        help="Directory where vocabulary artifacts will be written.",
    )
    parser.add_argument("--vocab-size", type=int, default=DEFAULT_VOCAB_SIZE)
    parser.add_argument("--min-frequency", type=int, default=DEFAULT_MIN_FREQUENCY)
    parser.add_argument("--max-sequence-length", type=int, default=DEFAULT_MAX_SEQUENCE_LENGTH)
    args = parser.parse_args()

    build_from_dataset(
        dataset_path=args.dataset,
        output_dir=args.output_dir,
        vocab_size=args.vocab_size,
        min_frequency=args.min_frequency,
        max_sequence_length=args.max_sequence_length,
    )


if __name__ == "__main__":
    main()

