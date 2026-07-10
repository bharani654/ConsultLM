import unittest

from apps.api.app.recommendation import generate_recommendation


class RecommendationEngineTests(unittest.TestCase):
    def test_transport_delay_generates_department_action_and_high_priority(self) -> None:
        result = generate_recommendation(
            comment="Public buses are frequently delayed during peak hours.",
            sentiment="Negative",
            emotion="frustration",
            topic="transport",
            confidence_scores={"sentiment": 0.96, "emotion": 0.81, "topic": 0.98},
        )

        self.assertEqual(result.issue_category, "Bus delay during peak hours")
        self.assertEqual(result.responsible_department, "Transport Department")
        self.assertEqual(result.priority, "High")
        self.assertEqual(result.severity, "Major")
        self.assertEqual(
            result.suggested_action,
            "Increase bus frequency during peak hours and review route scheduling",
        )
        self.assertEqual(
            result.ai_summary,
            "The citizen reports repeated public bus delays during busy hours",
        )
        self.assertEqual(result.escalation_level, "Department review")
        self.assertEqual(result.estimated_resolution_time, "3-7 working days")

    def test_healthcare_waiting_time_has_health_department_action(self) -> None:
        result = generate_recommendation(
            comment="The hospital waiting time is too long.",
            sentiment="Negative",
            emotion="concern",
            topic="healthcare",
            confidence_scores={"sentiment": 0.9, "emotion": 0.7, "topic": 0.9},
        )

        self.assertEqual(result.issue_category, "Long hospital waiting time")
        self.assertEqual(result.responsible_department, "Health Department")
        self.assertEqual(result.priority, "High")
        self.assertEqual(result.severity, "Major")
        self.assertEqual(result.escalation_level, "Immediate departmental review")
        self.assertEqual(result.estimated_resolution_time, "2-5 working days")
        self.assertEqual(
            result.suggested_action,
            "Increase doctor availability and improve appointment scheduling",
        )

    def test_healthcare_evening_slots_generates_accessibility_case(self) -> None:
        result = generate_recommendation(
            comment="The clinic appointment system is helpful, but evening slots are still too limited for working families.",
            sentiment="Mixed",
            emotion="concern",
            topic="healthcare",
            confidence_scores={"sentiment": 0.86, "emotion": 0.74, "topic": 0.91},
        )

        self.assertEqual(result.issue_category, "Healthcare Service Accessibility")
        self.assertEqual(result.responsible_department, "Health Department")
        self.assertEqual(result.priority, "High")
        self.assertEqual(result.severity, "Major")
        self.assertEqual(result.suggested_action, "Increase evening appointment slots and review staffing")
        self.assertEqual(
            result.ai_summary,
            "Patients appreciate the appointment system but limited evening slots affect working families",
        )

    def test_general_factual_statement_stays_low_priority(self) -> None:
        result = generate_recommendation(
            comment="The Eiffel Tower is the tallest landmark in Paris.",
            sentiment="Neutral",
            emotion="neutral",
            topic="general",
            confidence_scores={"sentiment": 0.99, "emotion": 0.91, "topic": 0.99},
        )

        self.assertEqual(result.issue_category, "General factual statement")
        self.assertEqual(result.responsible_department, "General Administration")
        self.assertEqual(result.priority, "Low")
        self.assertEqual(result.severity, "Minor")
        self.assertEqual(result.escalation_level, "Routine logging")


if __name__ == "__main__":
    unittest.main()
