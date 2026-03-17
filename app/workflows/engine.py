from app.models.schemas import ProcessRequest, ProcessResponse, WorkflowRecord
from app.repositories.workflow_repository import WorkflowRepository
from app.services.classification import ClassificationService
from app.services.policy import DecisionPolicy
from app.services.validation import ValidationService


class AutomationEngine:
    def __init__(
        self,
        repository: WorkflowRepository,
        classifier: ClassificationService,
        validator: ValidationService,
        policy: DecisionPolicy,
    ) -> None:
        self.repository = repository
        self.classifier = classifier
        self.validator = validator
        self.policy = policy

    def process(self, request: ProcessRequest) -> ProcessResponse:
        result = self.classifier.classify(request)
        self.validator.validate(result)
        status, requires_human_approval, approval_reason = self.policy.evaluate(result)
        record = WorkflowRecord(
            status=status,
            source=request.source,
            requester=request.requester,
            subject=request.subject,
            content=request.content,
            labels=request.labels,
            metadata=request.metadata,
            category=result.category,
            intent=result.intent,
            urgency=result.urgency,
            confidence=result.confidence,
            recommended_actions=result.recommended_actions,
            risk_flags=result.risk_flags,
            summary=result.summary,
            requires_human_approval=requires_human_approval,
            approval_reason=approval_reason,
        )
        saved = self.repository.save(record)
        return ProcessResponse(
            workflow_id=saved.workflow_id,
            status=saved.status,
            category=saved.category,
            intent=saved.intent,
            urgency=saved.urgency,
            confidence=saved.confidence,
            recommended_actions=saved.recommended_actions,
            requires_human_approval=saved.requires_human_approval,
            approval_reason=saved.approval_reason,
            summary=saved.summary,
        )
