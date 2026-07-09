import importlib.util
import os
import unittest
from unittest.mock import patch


FASTAPI_AVAILABLE = importlib.util.find_spec("fastapi") is not None


@unittest.skipUnless(FASTAPI_AVAILABLE, "FastAPI is not installed in this environment")
class SupabaseAuthLookupTests(unittest.TestCase):
    def test_get_current_user_uses_supabase_auth_get_user_without_jwt_secret(self) -> None:
        from apps.api.app.auth import AuthenticatedUser, get_current_user

        class Credentials:
            scheme = "Bearer"
            credentials = "browser-access-token"

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://project.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=True,
        ), patch(
            "apps.api.app.auth._get_user_from_supabase_auth",
            return_value=AuthenticatedUser(id="user-1", email="user@example.com"),
        ) as auth_lookup, patch("builtins.print") as print_call:
            user = get_current_user(Credentials())

        self.assertEqual(user.id, "user-1")
        self.assertEqual(user.email, "user@example.com")
        auth_lookup.assert_called_once_with("browser-access-token")
        print_call.assert_any_call("Authentication verification path: supabase_auth_get_user")

    def test_get_current_user_never_uses_jwt_fallback_when_auth_lookup_fails(self) -> None:
        from fastapi import HTTPException

        import apps.api.app.auth as auth
        from apps.api.app.auth import get_current_user

        class Credentials:
            scheme = "Bearer"
            credentials = "browser-access-token"

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://project.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
                "SUPABASE_JWT_SECRET": "jwt-secret",
            },
            clear=True,
        ), patch(
            "apps.api.app.auth._get_user_from_supabase_auth",
            side_effect=HTTPException(status_code=401, detail="token rejected"),
        ) as auth_lookup, patch("builtins.print") as print_call, self.assertRaises(
            HTTPException
        ) as error:
            get_current_user(Credentials())

        self.assertFalse(hasattr(auth, "_verify_supabase_jwt"))
        self.assertEqual(error.exception.status_code, 401)
        self.assertEqual(
            error.exception.detail,
            "Invalid authentication token. Supabase Auth lookup failed: token rejected",
        )
        auth_lookup.assert_called_once_with("browser-access-token")
        print_call.assert_any_call("Authentication verification path: supabase_auth_get_user")
        print_call.assert_any_call("Authentication verification path: supabase_auth_get_user_failed")

    def test_get_current_user_requires_supabase_auth_lookup_configuration(self) -> None:
        from fastapi import HTTPException

        from apps.api.app.auth import get_current_user

        class Credentials:
            scheme = "Bearer"
            credentials = "browser-access-token"

        with patch.dict(os.environ, {"SUPABASE_JWT_SECRET": "jwt-secret"}, clear=True), patch(
            "builtins.print"
        ) as print_call, self.assertRaises(HTTPException) as error:
            get_current_user(Credentials())

        self.assertEqual(error.exception.status_code, 503)
        self.assertEqual(error.exception.detail, "Supabase Auth lookup is not configured")
        print_call.assert_called_once_with(
            "Authentication verification path: supabase_auth_get_user_not_configured"
        )

    def test_get_current_user_requires_bearer_scheme(self) -> None:
        from fastapi import HTTPException

        from apps.api.app.auth import get_current_user

        class Credentials:
            scheme = "Basic"
            credentials = "browser-access-token"

        with self.assertRaises(HTTPException) as error:
            get_current_user(Credentials())

        self.assertEqual(error.exception.status_code, 401)
        self.assertEqual(error.exception.detail, "Authorization header must use Bearer token")

    def test_me_accepts_authorization_bearer_access_token(self) -> None:
        from fastapi.testclient import TestClient

        from apps.api.app.auth import AuthenticatedUser
        from apps.api.app.main import app

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://project.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=True,
        ), patch(
            "apps.api.app.auth._get_user_from_supabase_auth",
            return_value=AuthenticatedUser(id="user-1", email="user@example.com"),
        ) as auth_lookup, patch("builtins.print") as print_call:
            response = TestClient(app).get(
                "/me",
                headers={"Authorization": "Bearer browser-access-token"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"id": "user-1", "email": "user@example.com"})
        auth_lookup.assert_called_once_with("browser-access-token")
        print_call.assert_any_call("Authentication verification path: supabase_auth_get_user")


if __name__ == "__main__":
    unittest.main()
