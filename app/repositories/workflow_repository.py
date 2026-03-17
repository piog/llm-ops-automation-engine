from collections.abc import Iterable

from app.models.schemas import WorkflowRecord


class WorkflowRepository:
    def __init__(self) -> None:
        self._store: dict[str, WorkflowRecord] = {}

    def save(self, record: WorkflowRecord) -> WorkflowRecord:
        self._store[record.workflow_id] = record
        return record

    def get(self, workflow_id: str) -> WorkflowRecord | None:
        return self._store.get(workflow_id)

    def list(self) -> Iterable[WorkflowRecord]:
        return self._store.values()
