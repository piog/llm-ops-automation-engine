import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
FIXTURES = Path(__file__).resolve().parent.parent / "app" / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def test_healthcheck() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_low_risk_ticket_is_auto_executed() -> None:
    response = client.post("/api/v1/workflows/process", json=load_fixture("low_risk_ticket.json"))
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "auto_executed"
    assert body["requires_human_approval"] is False


def test_urgent_email_requires_approval_and_can_be_approved() -> None:
    create = client.post("/api/v1/workflows/process", json=load_fixture("urgent_access_email.json"))
    workflow_id = create.json()["workflow_id"]
    assert create.json()["status"] == "awaiting_approval"

    review = client.post(
        f"/api/v1/workflows/{workflow_id}/approve",
        json={"reviewer": "teamlead", "notes": "Verified with IT on call."},
    )
    assert review.status_code == 200
    assert review.json()["status"] == "approved"
    assert review.json()["reviewer"] == "teamlead"


def test_unknown_item_is_rejected_due_to_low_confidence() -> None:
    payload = {
        "source": "email",
        "requester": "unknown@acme.io",
        "subject": "Need a thing",
        "content": "Please help with a weird thing that does not match known patterns but matters later.",
        "labels": [],
        "metadata": {},
    }
    response = client.post("/api/v1/workflows/process", json=payload)
    assert response.status_code == 201
    assert response.json()["status"] == "rejected"
