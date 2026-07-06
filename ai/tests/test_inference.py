import importlib.util
import tempfile
import unittest
from pathlib import Path


TORCH_AVAILABLE = importlib.util.find_spec("torch") is not None


@unittest.skipUnless(TORCH_AVAILABLE, "PyTorch is not installed in this environment")
class ConsultLMInferenceTests(unittest.TestCase):
    def test_predict_returns_all_heads(self) -> None:
        from consultlm_ai.inference import predict
        from consultlm_ai.training import TrainingConfig, train

        with tempfile.TemporaryDirectory() as tmp_dir:
            train(
                TrainingConfig(
                    output_dir=Path(tmp_dir),
                    run_id="inference-test-run",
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
            result = predict(
                "The clinic service is reliable.",
                checkpoint_path=Path(tmp_dir) / "inference-test-run" / "model_checkpoint.pt",
                device_name="cpu",
            )

        self.assertIn("sentiment", result)
        self.assertIn("emotion", result)
        self.assertIn("topic", result)

    def test_missing_checkpoint_raises_file_not_found(self) -> None:
        from consultlm_ai.inference import predict

        with self.assertRaises(FileNotFoundError):
            predict(
                "The clinic service is reliable.",
                checkpoint_path=Path("missing-checkpoint.pt"),
                device_name="cpu",
            )


if __name__ == "__main__":
    unittest.main()

