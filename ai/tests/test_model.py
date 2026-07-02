import importlib.util
import unittest


TORCH_AVAILABLE = importlib.util.find_spec("torch") is not None


@unittest.skipUnless(TORCH_AVAILABLE, "PyTorch is not installed in this environment")
class ConsultLMTransformerTests(unittest.TestCase):
    def test_forward_pass_returns_expected_logits(self) -> None:
        import torch

        from consultlm_ai.model import ConsultLMModelConfig, ConsultLMTransformer

        model = ConsultLMTransformer(ConsultLMModelConfig(vocab_size=500))
        input_ids = torch.randint(0, 500, (2, 16))
        attention_mask = torch.ones((2, 16), dtype=torch.long)

        outputs = model(input_ids=input_ids, attention_mask=attention_mask)

        self.assertEqual(outputs["sentiment_logits"].shape, (2, 4))
        self.assertEqual(outputs["emotion_logits"].shape, (2, 14))
        self.assertEqual(outputs["topic_logits"].shape, (2, 5))

    def test_forward_pass_accepts_padding_mask(self) -> None:
        import torch

        from consultlm_ai.model import ConsultLMModelConfig, ConsultLMTransformer

        model = ConsultLMTransformer(ConsultLMModelConfig(vocab_size=500))
        input_ids = torch.randint(0, 500, (2, 16))
        attention_mask = torch.ones((2, 16), dtype=torch.long)
        attention_mask[:, -4:] = 0

        outputs = model(input_ids=input_ids, attention_mask=attention_mask)

        self.assertEqual(set(outputs.keys()), {"sentiment_logits", "emotion_logits", "topic_logits"})

    def test_rejects_sequences_longer_than_configured_maximum(self) -> None:
        import torch

        from consultlm_ai.model import ConsultLMModelConfig, ConsultLMTransformer

        model = ConsultLMTransformer(ConsultLMModelConfig(vocab_size=500, max_sequence_length=8))
        input_ids = torch.randint(0, 500, (2, 9))
        attention_mask = torch.ones((2, 9), dtype=torch.long)

        with self.assertRaises(ValueError):
            model(input_ids=input_ids, attention_mask=attention_mask)


if __name__ == "__main__":
    unittest.main()

