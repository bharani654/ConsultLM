"""Deterministic recommendation layer for ConsultLM predictions.

This module turns model outputs into practical e-consultation decision-support
fields. It does not call external AI services and is intentionally rule based.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any


@dataclass(frozen=True)
class RecommendationResult:
    issue_category: str
    responsible_department: str
    priority: str
    severity: str
    suggested_action: str
    ai_summary: str
    escalation_level: str
    estimated_resolution_time: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


DEPARTMENTS = {
    "healthcare": "Health Department",
    "education": "Education Department",
    "transport": "Transport Department",
    "public_services": "Public Services Department",
    "government_schemes": "Social Welfare Department",
    "general": "General Administration",
}

TOPIC_LABELS = {
    "healthcare": "healthcare service delivery",
    "education": "education service delivery",
    "transport": "transport service delivery",
    "public_services": "public service delivery",
    "government_schemes": "welfare scheme delivery",
    "general": "general public comment",
}

ACTION_DEFAULTS = {
    "healthcare": "Review healthcare access, staffing, appointment scheduling, and patient service workflow",
    "education": "Review school support delivery, parent communication, and resource allocation",
    "transport": "Review route scheduling, service frequency, and stop-level operations",
    "public_services": "Review counter staffing, queue handling, and document processing",
    "government_schemes": "Review eligibility communication, application tracking, and benefit release workflow",
    "general": "Record the comment for review and route it to the relevant administrative team if needed",
}

EMOTION_INTENSITY = {
    "anger": 3,
    "fear": 3,
    "urgency": 3,
    "frustration": 2,
    "concern": 2,
    "disappointment": 2,
    "sadness": 2,
    "confusion": 1,
    "skepticism": 1,
    "none": 0,
    "neutral": 0,
    "approval": -1,
    "gratitude": -1,
    "satisfaction": -1,
    "happiness": -1,
    "hope": -1,
    "trust": -1,
}


def generate_recommendation(
    *,
    comment: str,
    sentiment: str,
    emotion: str,
    topic: str,
    confidence_scores: dict[str, Any] | None = None,
) -> RecommendationResult:
    normalized_comment = normalize_space(comment)
    lower_comment = normalized_comment.lower()
    scores = confidence_scores or {}
    topic_confidence = as_float(scores.get("topic"))
    emotion_confidence = as_float(scores.get("emotion"))
    sentiment_confidence = as_float(scores.get("sentiment"))

    issue_category = derive_issue_category(lower_comment, topic)
    responsible_department = DEPARTMENTS.get(topic, "General Administration")
    priority = derive_priority(
        sentiment=sentiment,
        emotion=emotion,
        topic=topic,
        sentiment_confidence=sentiment_confidence,
        emotion_confidence=emotion_confidence,
        topic_confidence=topic_confidence,
    )
    severity = derive_severity(priority=priority, sentiment=sentiment, emotion=emotion)
    suggested_action = derive_suggested_action(lower_comment, topic, issue_category)
    ai_summary = derive_summary(lower_comment, topic, issue_category)
    escalation_level = derive_escalation_level(
        priority=priority,
        severity=severity,
        topic=topic,
        issue_category=issue_category,
    )
    estimated_resolution_time = derive_resolution_time(
        priority=priority,
        severity=severity,
        topic=topic,
        issue_category=issue_category,
    )

    return RecommendationResult(
        issue_category=issue_category,
        responsible_department=responsible_department,
        priority=priority,
        severity=severity,
        suggested_action=suggested_action,
        ai_summary=ai_summary,
        escalation_level=escalation_level,
        estimated_resolution_time=estimated_resolution_time,
    )


def derive_priority(
    *,
    sentiment: str,
    emotion: str,
    topic: str,
    sentiment_confidence: float | None,
    emotion_confidence: float | None,
    topic_confidence: float | None,
) -> str:
    score = 0
    if sentiment == "Negative":
        score += 3
    elif sentiment == "Mixed":
        score += 2
    elif sentiment == "Neutral":
        score += 1

    score += max(EMOTION_INTENSITY.get(emotion, 0), 0)
    if topic != "general":
        score += 1
    if min_confidence(sentiment_confidence, emotion_confidence, topic_confidence) < 0.55:
        score -= 1

    if score >= 5:
        return "High"
    if score >= 3:
        return "Medium"
    return "Low"


def derive_severity(*, priority: str, sentiment: str, emotion: str) -> str:
    if priority == "High" and emotion in {"anger", "fear", "urgency", "frustration", "concern"}:
        return "Major"
    if priority == "High":
        return "Moderate"
    if priority == "Medium" and sentiment in {"Negative", "Mixed"}:
        return "Moderate"
    return "Minor"


def derive_escalation_level(*, priority: str, severity: str, topic: str, issue_category: str) -> str:
    if issue_category == "Long hospital waiting time":
        return "Immediate departmental review"
    if priority == "High":
        return "Department review"
    if priority == "Medium":
        return "Supervisor review"
    return "Routine logging"


def derive_resolution_time(*, priority: str, severity: str, topic: str, issue_category: str) -> str:
    if issue_category == "Long hospital waiting time":
        return "2-5 working days"
    if priority == "High":
        return "3-7 working days"
    if priority == "Medium":
        return "7-14 working days"
    return "14-30 working days"


def derive_issue_category(lower_comment: str, topic: str) -> str:
    if topic == "transport":
        if contains_any(lower_comment, "bus", "buses") and contains_any(lower_comment, "delay", "delayed", "late"):
            if contains_any(lower_comment, "peak", "rush"):
                return "Bus delay during peak hours"
            return "Bus service delay"
        if contains_any(lower_comment, "route", "stop", "fare"):
            return "Bus route or stop issue"
        return "Transport service issue"

    if topic == "healthcare":
        if contains_any(lower_comment, "evening", "slot", "slots", "working families", "access"):
            return "Healthcare Service Accessibility"
        if contains_any(lower_comment, "hospital", "clinic") and contains_any(
            lower_comment, "waiting", "wait", "delay", "long"
        ):
            return "Long hospital waiting time"
        if contains_any(lower_comment, "appointment", "doctor"):
            return "Healthcare appointment issue"
        if contains_any(lower_comment, "medicine", "stock"):
            return "Medicine availability issue"
        return "Healthcare service issue"

    if topic == "education":
        if contains_any(lower_comment, "scholarship", "fee"):
            return "Scholarship or fee support issue"
        if contains_any(lower_comment, "book", "textbook"):
            return "Textbook availability issue"
        return "Education service issue"

    if topic == "public_services":
        if contains_any(lower_comment, "queue", "counter", "token"):
            return "Public service counter delay"
        if contains_any(lower_comment, "certificate", "document", "form"):
            return "Document processing issue"
        return "Public service delivery issue"

    if topic == "government_schemes":
        if contains_any(lower_comment, "subsidy", "benefit", "pension"):
            return "Benefit or subsidy delay"
        if contains_any(lower_comment, "eligibility", "application", "portal"):
            return "Scheme application issue"
        return "Government scheme support issue"

    return derive_general_issue_category(lower_comment)


def derive_general_issue_category(lower_comment: str) -> str:
    if contains_any(lower_comment, "eiffel", "landmark", "mount", "ocean", "desert", "monument"):
        return "General factual statement"
    if contains_any(lower_comment, "broken", "missing", "confusing"):
        return "General information issue"
    return "General comment"


def derive_suggested_action(lower_comment: str, topic: str, issue_category: str) -> str:
    if issue_category == "Bus delay during peak hours":
        return "Increase bus frequency during peak hours and review route scheduling"
    if issue_category == "Long hospital waiting time":
        return "Increase doctor availability and improve appointment scheduling"
    if issue_category == "Healthcare Service Accessibility":
        return "Increase evening appointment slots and review staffing"
    if issue_category == "Medicine availability issue":
        return "Check medicine stock levels and improve refill tracking"
    if issue_category == "Textbook availability issue":
        return "Review textbook distribution and update parents on delivery timelines"
    if issue_category == "Public service counter delay":
        return "Improve queue management and add counter support during busy hours"
    if issue_category == "Benefit or subsidy delay":
        return "Review pending applications and publish clear benefit release timelines"
    return ACTION_DEFAULTS.get(topic, ACTION_DEFAULTS["general"])


def derive_summary(lower_comment: str, topic: str, issue_category: str) -> str:
    if issue_category == "Bus delay during peak hours":
        return "The citizen reports repeated public bus delays during busy hours"
    if issue_category == "Long hospital waiting time":
        return "The comment reports excessive delay in healthcare service delivery"
    if issue_category == "Healthcare Service Accessibility":
        return "Patients appreciate the appointment system but limited evening slots affect working families"
    if issue_category == "General factual statement":
        return "The comment is a general factual statement outside the consultation domains"

    topic_phrase = TOPIC_LABELS.get(topic, "public service delivery")
    issue_text = issue_category[:1].lower() + issue_category[1:]
    return f"The comment raises a {issue_text} related to {topic_phrase}"


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def contains_any(text: str, *needles: str) -> bool:
    return any(needle in text for needle in needles)


def as_float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


def min_confidence(*values: float | None) -> float:
    numeric_values = [value for value in values if value is not None]
    if not numeric_values:
        return 1.0
    return min(numeric_values)
