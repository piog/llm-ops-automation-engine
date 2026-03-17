import pytest

from app.models.schemas import ClassificationResult, Urgency
from app.services.validation import ValidationService


def test_validation_rejects_unsafe_actions() -> None:
    result = ClassificationResult(
        category="security",
        intent="delete_records",
        urgency=Urgency.high,
        confidence=0.95,
        recommended_actions=["delete_customer_records"],
        risk_flags=["data_loss"],
        summary="Potentially destructive action plan.",
    )

    with pytest.raises(ValueError):
        ValidationService().validate(result)
