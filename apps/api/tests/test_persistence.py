import os
import unittest
from unittest.mock import patch

from apps.api.app import persistence


class FakeInsertQuery:
    def __init__(self) -> None:
        self.payload = None

    def insert(self, payload):
        self.payload = payload
        return self

    def execute(self):
        return type("Response", (), {"data": [self.payload]})()


class FakeHistoryQuery:
    def __init__(self) -> None:
        self.selected = None
        self.filters = []
        self.ordering = None
        self.row_limit = None

    def select(self, fields):
        self.selected = fields
        return self

    def eq(self, column, value):
        self.filters.append((column, value))
        return self

    def order(self, column, desc=False):
        self.ordering = (column, desc)
        return self

    def limit(self, value):
        self.row_limit = value
        return self

    def execute(self):
        return type("Response", (), {"data": [{"comment": "Stored comment"}]})()


class FakeSupabaseClient:
    def __init__(self, query) -> None:
        self.query = query
        self.schema_name = None
        self.table_name = None

    def schema(self, schema_name):
        self.schema_name = schema_name
        return self

    def table(self, table_name):
        self.table_name = table_name
        return self.query


class PersistenceTests(unittest.TestCase):
    def test_save_consultation_analysis_includes_user_id(self) -> None:
        query = FakeInsertQuery()
        client = FakeSupabaseClient(query)

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=False,
        ), patch.object(persistence, "create_supabase_client", return_value=client):
            result = persistence.save_consultation_analysis(
                user_id="00000000-0000-0000-0000-000000000001",
                comment="The clinic service is reliable.",
                sentiment="Positive",
                emotion="trust",
                topic="healthcare",
                confidence_scores={"sentiment": 0.7, "emotion": 0.6, "topic": 0.8},
                recommendation={
                    "issue_category": "Healthcare appointment issue",
                    "responsible_department": "Health Department",
                    "priority": "Medium",
                    "severity": "Moderate",
                    "suggested_action": "Review appointment scheduling",
                    "ai_summary": "The comment raises a healthcare issue",
                    "escalation_level": "Supervisor review",
                    "estimated_resolution_time": "7-14 working days",
                },
            )

        self.assertTrue(result.enabled)
        self.assertTrue(result.saved)
        self.assertEqual(client.schema_name, "public")
        self.assertEqual(client.table_name, "consultation_analysis")
        self.assertEqual(query.payload["user_id"], "00000000-0000-0000-0000-000000000001")
        self.assertEqual(query.payload["comment"], "The clinic service is reliable.")
        self.assertEqual(query.payload["topic_confidence"], 0.8)
        self.assertEqual(query.payload["responsible_department"], "Health Department")
        self.assertEqual(query.payload["priority"], "Medium")

    def test_fetch_consultation_history_filters_by_user_id(self) -> None:
        query = FakeHistoryQuery()
        client = FakeSupabaseClient(query)

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=False,
        ), patch.object(persistence, "create_supabase_client", return_value=client):
            result = persistence.fetch_consultation_history(
                user_id="00000000-0000-0000-0000-000000000002",
                limit=5,
            )

        self.assertTrue(result.enabled)
        self.assertEqual(result.records, [{"comment": "Stored comment"}])
        self.assertEqual(client.schema_name, "public")
        self.assertEqual(client.table_name, "consultation_analysis")
        self.assertIn(("user_id", "00000000-0000-0000-0000-000000000002"), query.filters)
        self.assertEqual(query.ordering, ("created_at", True))
        self.assertEqual(query.row_limit, 5)

    def test_fetch_consultation_history_reports_schema_cache_hint(self) -> None:
        class MissingColumnQuery(FakeHistoryQuery):
            def execute(self):
                raise Exception("column consultation_analysis.user_id does not exist")

        query = MissingColumnQuery()
        client = FakeSupabaseClient(query)

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=False,
        ), patch.object(persistence, "create_supabase_client", return_value=client):
            result = persistence.fetch_consultation_history(
                user_id="00000000-0000-0000-0000-000000000002",
                limit=5,
            )

        self.assertTrue(result.enabled)
        self.assertEqual(result.records, [])
        self.assertEqual(result.error, "supabase_history_fetch_failed")

    def test_fetch_consultation_history_falls_back_when_decision_columns_are_missing(self) -> None:
        class MissingDecisionColumnQuery(FakeHistoryQuery):
            def __init__(self) -> None:
                super().__init__()
                self.calls = 0

            def execute(self):
                self.calls += 1
                if "issue_category" in (self.selected or ""):
                    raise Exception("column consultation_analysis.issue_category does not exist")
                return type("Response", (), {"data": [{"comment": "Legacy stored comment"}]})()

        query = MissingDecisionColumnQuery()
        client = FakeSupabaseClient(query)

        with patch.dict(
            os.environ,
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_SERVICE_ROLE_KEY": "service-role",
            },
            clear=False,
        ), patch.object(persistence, "create_supabase_client", return_value=client):
            result = persistence.fetch_consultation_history(
                user_id="00000000-0000-0000-0000-000000000002",
                limit=5,
            )

        self.assertTrue(result.enabled)
        self.assertEqual(result.records, [{"comment": "Legacy stored comment"}])
        self.assertEqual(query.calls, 2)


if __name__ == "__main__":
    unittest.main()
