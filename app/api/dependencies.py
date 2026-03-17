from functools import lru_cache

from app.core.config import get_settings
from app.repositories.workflow_repository import WorkflowRepository
from app.services.approval import ApprovalService
from app.services.classification import ClassificationService
from app.services.policy import DecisionPolicy
from app.services.validation import ValidationService
from app.workflows.engine import AutomationEngine


@lru_cache
def get_repository() -> WorkflowRepository:
    return WorkflowRepository()


@lru_cache
def get_engine() -> AutomationEngine:
    settings = get_settings()
    repository = get_repository()
    return AutomationEngine(
        repository=repository,
        classifier=ClassificationService(),
        validator=ValidationService(),
        policy=DecisionPolicy(settings),
    )


@lru_cache
def get_approval_service() -> ApprovalService:
    return ApprovalService(get_repository())
