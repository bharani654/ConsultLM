import importlib.util
import tempfile
import unittest
from pathlib import Path


TORCH_AVAILABLE = importlib.util.find_spec("torch") is not None


@unittest.skipUnless(TORCH_AVAILABLE, "PyTorch is not installed in this environment")
class ConsultLMTrainingTests(unittest.TestCase):
    def test_load_sample_dataset_and_split(self) -> None:
        from consultlm_ai.training import load_sample_dataset, split_records

        records = load_sample_dataset(Path("ai/data/raw/consultation_comments_sample_100.csv"))
        train_records, validation_records, test_records = split_records(
            records,
            validation_ratio=0.15,
            test_ratio=0.15,
            seed=42,
        )

        self.assertEqual(len(records), 100)
        self.assertEqual(len(train_records), 70)
        self.assertEqual(len(validation_records), 15)
        self.assertEqual(len(test_records), 15)

    def test_dataset_item_contains_model_inputs_and_labels(self) -> None:
        from consultlm_ai.tokenizer import ConsultLMTokenizer
        from consultlm_ai.training import ConsultationDataset, load_sample_dataset

        tokenizer = ConsultLMTokenizer.from_files(
            Path("ai/tokenizer/vocab.json"),
            Path("ai/tokenizer/vocabulary_metadata.json"),
        )
        records = load_sample_dataset(Path("ai/data/raw/consultation_comments_sample_100.csv"))[:2]
        dataset = ConsultationDataset(records, tokenizer, max_sequence_length=128)

        item = dataset[0]

        self.assertEqual(item["input_ids"].shape[0], 128)
        self.assertEqual(item["attention_mask"].shape[0], 128)
        self.assertIn("sentiment_labels", item)
        self.assertIn("emotion_labels", item)
        self.assertIn("topic_labels", item)

    def test_training_writes_checkpoint_and_metrics_with_small_config(self) -> None:
        from consultlm_ai.training import TrainingConfig, train

        with tempfile.TemporaryDirectory() as tmp_dir:
            metrics = train(
                TrainingConfig(
                    output_dir=Path(tmp_dir),
                    run_id="unit-test-run",
                    epochs=1,
                    batch_size=16,
                    max_sequence_length=32,
                    hidden_size=16,
                    num_transformer_layers=1,
                    num_attention_heads=4,
                    feedforward_size=32,
                    dropout=0.0,
                )
            )
            run_dir = Path(tmp_dir) / "unit-test-run"

            self.assertTrue((run_dir / "model_checkpoint.pt").exists())
            self.assertTrue((run_dir / "training_metrics.json").exists())
            self.assertTrue((run_dir / "evaluation_summary.json").exists())
            self.assertTrue((run_dir / "validation_confusion_matrix_sentiment.csv").exists())
            self.assertTrue((run_dir / "test_classification_report_topic.csv").exists())
            self.assertEqual(metrics["run_id"], "unit-test-run")
            self.assertIn("test", metrics)


if __name__ == "__main__":
    unittest.main()
