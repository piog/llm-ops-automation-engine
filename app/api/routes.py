from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import get_approval_service, get_engine, get_repository
from app.models.schemas import ProcessRequest, ProcessResponse, ReviewRequest, WorkflowRecord

router = APIRouter(prefix="/api/v1")


@router.post("/workflows/process", response_model=ProcessResponse, status_code=status.HTTP_201_CREATED)
def process_workflow(request: ProcessRequest) -> ProcessResponse:
    return get_engine().process(request)


@router.get("/workflows", response_model=list[WorkflowRecord])
def list_workflows() -> list[WorkflowRecord]:
    return list(get_repository().list())


@router.get("/workflows/{workflow_id}", response_model=WorkflowRecord)
def get_workflow(workflow_id: str) -> WorkflowRecord:
    record = get_repository().get(workflow_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return record


@router.post("/workflows/{workflow_id}/approve", response_model=WorkflowRecord)
def approve_workflow(workflow_id: str, review: ReviewRequest) -> WorkflowRecord:
    return get_approval_service().approve(workflow_id, review)


@router.post("/workflows/{workflow_id}/reject", response_model=WorkflowRecord)
def reject_workflow(workflow_id: str, review: ReviewRequest) -> WorkflowRecord:
    return get_approval_service().reject(workflow_id, review)
