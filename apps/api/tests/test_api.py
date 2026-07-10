import importlib.util
import os
import unittest
from unittest.mock import patch


FASTAPI_AVAILABLE = importlib.util.find_spec("fastapi") is not None


class CorsOriginParsingTests(unittest.TestCase):
    def test_parse_cors_origins_accepts_wildcard(self) -> None:
        from apps.api.app.config import parse_cors_origins

        self.assertEqual(parse_cors_origins("*"), ["*"])
        self.assertEqual(parse_cors_origins(" https://app.example.com , * "), ["*"])

    def test_parse_cors_origins_accepts_comma_separated_origins(self) -> None:
        from apps.api.app.config import parse_cors_origins

        self.assertEqual(
            parse_cors_origins("https://one.example.com, https://two.example.com/"),
            ["https://one.example.com", "https://two.example.com"],
        )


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

        from apps.api.app.auth import AuthenticatedUser, get_current_user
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

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        original = main.run_local_prediction
        main.run_local_prediction = fake_prediction
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(main.app).post(
                "/predict",
                json={"comment": "The clinic service is reliable."},
            )
        finally:
            main.run_local_prediction = original
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sentiment"], "Positive")
        self.assertEqual(response.json()["emotion"], "trust")
        self.assertEqual(response.json()["topic"], "healthcare")
        self.assertEqual(response.json()["confidence_scores"]["topic"], 0.8)
        self.assertEqual(response.json()["responsible_department"], "Health Department")
        self.assertIn("issue_category", response.json())
        self.assertIn("suggested_action", response.json())
        self.assertFalse(response.json()["stored"])

    def test_predict_rejects_blank_comment(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app.main import app

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(app).post("/predict", json={"comment": "   "})
        finally:
            app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 422)

    def test_cors_allows_local_vite_origin(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.main import app

        response = TestClient(app).options(
            "/predict",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "POST",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], "http://127.0.0.1:5173")

    def test_cors_wildcard_preflight_returns_200(self) -> None:
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        from fastapi.testclient import TestClient

        from apps.api.app.config import parse_cors_origins

        with patch.dict(os.environ, {"FRONTEND_ORIGINS": "*"}, clear=False):
            test_app = FastAPI()
            test_app.add_middleware(
                CORSMiddleware,
                allow_origins=parse_cors_origins(os.getenv("FRONTEND_ORIGINS")),
                allow_credentials=False,
                allow_methods=["*"],
                allow_headers=["*"],
            )

            @test_app.post("/predict")
            def predict() -> dict[str, bool]:
                return {"ok": True}

            response = TestClient(test_app).options(
                "/predict",
                headers={
                    "Origin": "https://consultlm.vercel.app",
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "authorization,content-type",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], "*")

    def test_history_endpoint_returns_records(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app import main

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        def fake_history(*, user_id: str, limit: int = 20):
            from apps.api.app.persistence import HistoryResult

            self.assertEqual(user_id, "00000000-0000-0000-0000-000000000001")
            self.assertEqual(limit, 10)
            return HistoryResult(
                enabled=True,
                records=[
                    {
                        "comment": "The bus route is helpful.",
                        "sentiment": "Positive",
                        "emotion": "approval",
                        "topic": "transport",
                        "sentiment_confidence": 0.7,
                        "emotion_confidence": 0.6,
                        "topic_confidence": 0.8,
                        "issue_category": "Bus service delay",
                        "responsible_department": "Transport Department",
                        "priority": "Medium",
                        "severity": "Moderate",
                        "suggested_action": "Review route scheduling",
                        "ai_summary": "The comment raises a bus issue",
                        "escalation_level": "Supervisor review",
                        "estimated_resolution_time": "7-14 working days",
                        "created_at": "2026-07-07T10:00:00Z",
                    }
                ],
            )

        original_fetch = main.fetch_consultation_history
        main.fetch_consultation_history = fake_history
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(main.app).get("/history?limit=10")
        finally:
            main.fetch_consultation_history = original_fetch
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        payload = response.json()
        self.assertTrue(payload["configured"])
        self.assertIsNone(payload["error"])
        self.assertEqual(payload["records"][0]["topic"], "transport")
        self.assertEqual(payload["records"][0]["confidence_scores"]["topic"], 0.8)
        self.assertEqual(payload["records"][0]["responsible_department"], "Transport Department")
        self.assertEqual(payload["records"][0]["priority"], "Medium")

    def test_history_endpoint_handles_missing_supabase(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app import main

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        def fake_history(*, user_id: str, limit: int = 20):
            from apps.api.app.persistence import HistoryResult

            return HistoryResult(enabled=False, records=[])

        original_fetch = main.fetch_consultation_history
        main.fetch_consultation_history = fake_history
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(main.app).get("/history")
        finally:
            main.fetch_consultation_history = original_fetch
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"records": [], "configured": False, "error": None})

    def test_history_endpoint_returns_safe_error_code(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app import main

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        def fake_history(*, user_id: str, limit: int = 20):
            from apps.api.app.persistence import HistoryResult

            return HistoryResult(
                enabled=True,
                records=[],
                error="supabase_history_fetch_failed",
            )

        original_fetch = main.fetch_consultation_history
        main.fetch_consultation_history = fake_history
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(main.app).get("/history")
        finally:
            main.fetch_consultation_history = original_fetch
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["error"], "supabase_history_fetch_failed")

    def test_predict_continues_when_supabase_save_fails(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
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

        def fake_save(**kwargs: object):
            from apps.api.app.persistence import PersistenceResult

            self.assertEqual(kwargs["user_id"], "00000000-0000-0000-0000-000000000001")
            self.assertEqual(kwargs["comment"], "The clinic service is reliable.")
            self.assertEqual(kwargs["recommendation"]["responsible_department"], "Health Department")
            return PersistenceResult(enabled=True, saved=False, error="supabase_save_failed")

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        original_predict = main.run_local_prediction
        original_save = main.save_consultation_analysis
        main.run_local_prediction = fake_prediction
        main.save_consultation_analysis = fake_save
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            response = TestClient(main.app).post(
                "/predict",
                json={"comment": "The clinic service is reliable."},
            )
        finally:
            main.run_local_prediction = original_predict
            main.save_consultation_analysis = original_save
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["stored"])

    def test_predict_logs_unexpected_prediction_error(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app import main

        def fake_prediction(comment: str) -> dict[str, object]:
            raise RuntimeError("numpy import exploded")

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        original_predict = main.run_local_prediction
        main.run_local_prediction = fake_prediction
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            with patch.object(main.LOGGER, "exception") as log_exception:
                response = TestClient(main.app).post(
                    "/predict",
                    json={"comment": "The clinic service is reliable."},
                )
        finally:
            main.run_local_prediction = original_predict
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"], "Prediction failed")
        log_exception.assert_called_once()
        self.assertIn("Prediction failed with unexpected error", log_exception.call_args.args[0])

    def test_predict_503_prints_checkpoint_exception_details(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser, get_current_user
        from apps.api.app import main

        def fake_prediction(comment: str) -> dict[str, object]:
            raise FileNotFoundError("missing checkpoint")

        def fake_user() -> AuthenticatedUser:
            return AuthenticatedUser(id="00000000-0000-0000-0000-000000000001", email="user@example.com")

        original_predict = main.run_local_prediction
        main.run_local_prediction = fake_prediction
        main.app.dependency_overrides[get_current_user] = fake_user
        try:
            with patch("builtins.print") as print_call:
                response = TestClient(main.app).post(
                    "/predict",
                    json={"comment": "The clinic service is reliable."},
                )
        finally:
            main.run_local_prediction = original_predict
            main.app.dependency_overrides.clear()

        self.assertEqual(response.status_code, 503)
        printed_text = "\n".join(str(call.args[0]) for call in print_call.call_args_list)
        self.assertIn("Prediction exception type: FileNotFoundError", printed_text)
        self.assertIn("Prediction exception message: missing checkpoint", printed_text)
        self.assertIn("Prediction exception traceback:", printed_text)


if __name__ == "__main__":
    unittest.main()
