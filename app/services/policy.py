from app.core.config import Settings
from app.models.schemas import ClassificationResult, WorkflowStatus


class DecisionPolicy:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def evaluate(self, result: ClassificationResult) -> tuple[WorkflowStatus, bool, str | None]:
        if result.confidence < self.settings.manual_approval_confidence_threshold:
            return WorkflowStatus.rejected, False, "Confidence below manual review threshold."

        if (
            result.confidence < self.settings.auto_approval_confidence_threshold
            or result.urgency.value == "high"
            or "external_communication" in result.risk_flags
            or "privileged_system_touchpoint" in result.risk_flags
        ):
            return (
                WorkflowStatus.awaiting_approval,
                True,
                "High urgency or elevated operational risk requires review.",
            )

        return WorkflowStatus.auto_executed, False, None
