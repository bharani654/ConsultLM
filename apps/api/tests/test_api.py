import importlib.util
import unittest


FASTAPI_AVAILABLE = importlib.util.find_spec("fastapi") is not None


@unittest.skipUnless(FASTAPI_AVAILABLE, "FastAPI is not installed in this environment")
class ConsultLMApiTests(unittest.TestCase):
    def test_health_endpoint(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.main import app

        response = TestClient(app).get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_predict_endpoint_returns_prediction(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app import main

        def fake_prediction(comment: str) -> dict[str, object]:
            return {
                "comment": comment,
                "sentiment": "Positive",
                "emotion": "trust",
                "topic": "healthcare",
                "confidence_scores": {
                    "sentiment": 0.7,
                    "emotion": 0.6,
                    "topic": 0.8,
                },
            }

        original = main.run_local_prediction
        main.run_local_prediction = fake_prediction
        try:
            response = TestClient(main.app).post(
                "/predict",
                json={"comment": "The clinic service is reliable."},
            )
        finally:
            main.run_local_prediction = original

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sentiment"], "Positive")
        self.assertEqual(response.json()["emotion"], "trust")
        self.assertEqual(response.json()["topic"], "healthcare")
        self.assertEqual(response.json()["confidence_scores"]["topic"], 0.8)

    def test_predict_rejects_blank_comment(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.main import app

        response = TestClient(app).post("/predict", json={"comment": "   "})

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()

