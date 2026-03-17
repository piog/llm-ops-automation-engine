from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class SourceType(str, Enum):
    ticket = "ticket"
    email = "email"
    task = "task"


class WorkflowStatus(str, Enum):
    auto_executed = "auto_executed"
    awaiting_approval = "awaiting_approval"
    approved = "approved"
    rejected = "rejected"


class Urgency(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class ProcessRequest(BaseModel):
    source: SourceType
    requester: str = Field(min_length=3, max_length=200)
    subject: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=10, max_length=5000)
    labels: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ClassificationResult(BaseModel):
    category: str
    intent: str
    urgency: Urgency
    confidence: float = Field(ge=0.0, le=1.0)
    recommended_actions: list[str] = Field(min_length=1)
    risk_flags: list[str] = Field(default_factory=list)
    summary: str = Field(min_length=10, max_length=280)

    @field_validator("recommended_actions")
    @classmethod
    def unique_actions(cls, value: list[str]) -> list[str]:
        normalized = [action.strip() for action in value if action.strip()]
        if len(normalized) != len(set(normalized)):
            raise ValueError("recommended_actions must be unique")
        return normalized


class WorkflowRecord(BaseModel):
    workflow_id: str = Field(default_factory=lambda: f"wf_{uuid4().hex[:12]}")
    status: WorkflowStatus
    source: SourceType
    requester: str
    subject: str
    content: str
    labels: list[str]
    metadata: dict[str, Any]
    category: str
    intent: str
    urgency: Urgency
    confidence: float
    recommended_actions: list[str]
    risk_flags: list[str]
    summary: str
    requires_human_approval: bool
    approval_reason: str | None = None
    reviewer: str | None = None
    review_notes: str | None = None


class ProcessResponse(BaseModel):
    workflow_id: str
    status: WorkflowStatus
    category: str
    intent: str
    urgency: Urgency
    confidence: float
    recommended_actions: list[str]
    requires_human_approval: bool
    approval_reason: str | None = None
    summary: str


class ReviewRequest(BaseModel):
    reviewer: str = Field(min_length=2, max_length=100)
    notes: str | None = Field(default=None, max_length=500)
