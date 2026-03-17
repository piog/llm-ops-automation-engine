from app.models.schemas import ClassificationResult

SAFE_ACTION_PREFIXES = (
    "verify_",
    "collect_",
    "route_",
    "request_",
    "send_",
    "offer_",
    "normalize_",
    "assign_",
)


class ValidationService:
    def validate(self, result: ClassificationResult) -> None:
        invalid_actions = [
            action for action in result.recommended_actions if not action.startswith(SAFE_ACTION_PREFIXES)
        ]
        if invalid_actions:
            raise ValueError(f"unsafe actions proposed: {', '.join(invalid_actions)}")
