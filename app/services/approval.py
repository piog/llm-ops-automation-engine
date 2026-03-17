from fastapi import HTTPException, status

from app.models.schemas import ReviewRequest, WorkflowRecord, WorkflowStatus
from app.repositories.workflow_repository import WorkflowRepository


class ApprovalService:
    def __init__(self, repository: WorkflowRepository) -> None:
        self.repository = repository

    def approve(self, workflow_id: str, review: ReviewRequest) -> WorkflowRecord:
        record = self._get_pending(workflow_id)
        updated = record.model_copy(
            update={
                "status": WorkflowStatus.approved,
                "reviewer": review.reviewer,
                "review_notes": review.notes,
            }
        )
        return self.repository.save(updated)

    def reject(self, workflow_id: str, review: ReviewRequest) -> WorkflowRecord:
        record = self._get_pending(workflow_id)
        updated = record.model_copy(
            update={
                "status": WorkflowStatus.rejected,
                "reviewer": review.reviewer,
                "review_notes": review.notes,
            }
        )
        return self.repository.save(updated)

    def _get_pending(self, workflow_id: str) -> WorkflowRecord:
        record = self.repository.get(workflow_id)
        if record is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
        if record.status is not WorkflowStatus.awaiting_approval:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Workflow is not awaiting approval",
            )
        return record
