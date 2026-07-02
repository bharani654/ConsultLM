import tempfile
import unittest
from pathlib import Path

from consultlm_ai.tokenizer import (
    ConsultLMTokenizer,
    build_from_dataset,
    build_vocabulary,
    read_comments_from_csv,
)


class ConsultLMTokenizerTests(unittest.TestCase):
    def test_build_vocabulary_includes_special_tokens(self) -> None:
        artifacts = build_vocabulary(["The clinic service is reliable.", "The service is useful."])

        self.assertEqual(artifacts.vocab["<PAD>"], 0)
        self.assertEqual(artifacts.vocab["<UNK>"], 1)
        self.assertEqual(artifacts.vocab["<BOS>"], 2)
        self.assertEqual(artifacts.vocab["<EOS>"], 3)
        self.assertEqual(artifacts.metadata["tokenizer_type"], "bpe_style_subword")

    def test_encode_and_decode_round_trip_known_text(self) -> None:
        artifacts = build_vocabulary(["clinic service", "clinic service"], min_frequency=1)
        tokenizer = ConsultLMTokenizer(artifacts.vocab, artifacts.metadata["merges"])

        encoded = tokenizer.encode("clinic service")
        decoded = tokenizer.decode(encoded)

        self.assertEqual(encoded[0], artifacts.vocab["<BOS>"])
        self.assertEqual(encoded[-1], artifacts.vocab["<EOS>"])
        self.assertEqual(decoded, "clinic service")

    def test_unknown_tokens_use_unk_id(self) -> None:
        artifacts = build_vocabulary(["bus bus"], min_frequency=2)
        tokenizer = ConsultLMTokenizer(artifacts.vocab, artifacts.metadata["merges"])

        encoded = tokenizer.encode("zzzz", add_special_tokens=False)

        self.assertTrue(encoded)
        self.assertTrue(all(token_id == artifacts.vocab["<UNK>"] for token_id in encoded))

    def test_build_from_phase_4_dataset_writes_artifacts(self) -> None:
        dataset_path = Path("ai/data/raw/consultation_comments_sample_100.csv")
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = Path(tmp_dir)
            artifacts = build_from_dataset(dataset_path, output_dir)

            self.assertTrue((output_dir / "vocab.json").exists())
            self.assertTrue((output_dir / "id_to_token.json").exists())
            self.assertTrue((output_dir / "vocabulary_metadata.json").exists())

        comments = read_comments_from_csv(dataset_path)

        self.assertEqual(len(comments), 100)
        self.assertEqual(artifacts.metadata["text_column"], "comment")


if __name__ == "__main__":
    unittest.main()
