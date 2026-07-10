"""Small encoder-only transformer architecture for ConsultLM.

This module implements only the Phase 10 model architecture. It does not include
training, inference serving, API, frontend, deployment, or database integration code.
"""

from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import Tensor, nn


SENTIMENT_LABELS = ("Positive", "Negative", "Neutral", "Mixed")
EMOTION_LABELS = (
    "none",
    "approval",
    "gratitude",
    "satisfaction",
    "happiness",
    "hope",
    "trust",
    "concern",
    "frustration",
    "anger",
    "disappointment",
    "fear",
    "confusion",
    "skepticism",
    "sadness",
    "urgency",
    "neutral",
)
TOPIC_LABELS = (
    "healthcare",
    "education",
    "transport",
    "public_services",
    "government_schemes",
    "general",
)


@dataclass(frozen=True)
class ConsultLMModelConfig:
    """Configuration for the first ConsultLM transformer encoder."""

    vocab_size: int
    max_sequence_length: int = 128
    hidden_size: int = 128
    num_transformer_layers: int = 2
    num_attention_heads: int = 4
    feedforward_size: int = 256
    dropout: float = 0.10
    pad_token_id: int = 0
    num_sentiment_labels: int = len(SENTIMENT_LABELS)
    num_emotion_labels: int = len(EMOTION_LABELS)
    num_topic_labels: int = len(TOPIC_LABELS)


class ConsultLMTransformer(nn.Module):
    """Encoder-only transformer with sentiment, emotion, and topic heads."""

    def __init__(self, config: ConsultLMModelConfig) -> None:
        super().__init__()
        if config.hidden_size % config.num_attention_heads != 0:
            raise ValueError("hidden_size must be divisible by num_attention_heads")

        self.config = config
        self.token_embeddings = nn.Embedding(
            config.vocab_size,
            config.hidden_size,
            padding_idx=config.pad_token_id,
        )
        self.position_embeddings = nn.Embedding(
            config.max_sequence_length,
            config.hidden_size,
        )
        self.embedding_dropout = nn.Dropout(config.dropout)

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=config.hidden_size,
            nhead=config.num_attention_heads,
            dim_feedforward=config.feedforward_size,
            dropout=config.dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(
            encoder_layer,
            num_layers=config.num_transformer_layers,
        )
        self.output_dropout = nn.Dropout(config.dropout)
        self.sentiment_head = nn.Linear(config.hidden_size, config.num_sentiment_labels)
        self.emotion_head = nn.Linear(config.hidden_size, config.num_emotion_labels)
        self.topic_head = nn.Linear(config.hidden_size, config.num_topic_labels)

    def forward(self, input_ids: Tensor, attention_mask: Tensor) -> dict[str, Tensor]:
        """Return logits for sentiment, emotion, and topic classification heads."""
        if input_ids.ndim != 2:
            raise ValueError("input_ids must have shape [batch_size, sequence_length]")
        if attention_mask.shape != input_ids.shape:
            raise ValueError("attention_mask must have the same shape as input_ids")

        batch_size, sequence_length = input_ids.shape
        if sequence_length > self.config.max_sequence_length:
            raise ValueError(
                "sequence_length cannot exceed max_sequence_length "
                f"({sequence_length} > {self.config.max_sequence_length})"
            )

        position_ids = torch.arange(sequence_length, device=input_ids.device).unsqueeze(0)
        position_ids = position_ids.expand(batch_size, sequence_length)

        embeddings = self.token_embeddings(input_ids) + self.position_embeddings(position_ids)
        embeddings = self.embedding_dropout(embeddings)

        padding_mask = attention_mask == 0
        encoded = self.encoder(embeddings, src_key_padding_mask=padding_mask)
        pooled = encoded[:, 0, :]
        pooled = self.output_dropout(pooled)

        return {
            "sentiment_logits": self.sentiment_head(pooled),
            "emotion_logits": self.emotion_head(pooled),
            "topic_logits": self.topic_head(pooled),
        }
