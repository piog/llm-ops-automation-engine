# llm-ops-automation-engine

Production-style portfolio project for AI/LLM operations workflows. The repository demonstrates how to structure a queue-ready FastAPI backend that ingests operational work items, validates structured outputs, applies automation policies, and routes human approvals when confidence or risk thresholds require oversight.

## Highlights

- FastAPI backend with clean service boundaries
- Ticket, email, and task processing workflows
- Structured output contracts with strict validation
- Queue-ready design with repository abstraction for future worker backends
- Human-in-the-loop approval flow for medium/high-risk actions
- Example fixtures and deterministic business rules for local demos
- Docker, docker-compose, Makefile, and automated tests

## Architecture

```text
API Layer
  └─ WorkflowController (FastAPI routes)
      └─ AutomationEngine
          ├─ IntakeNormalizer
          ├─ ClassificationService
          ├─ ValidationService
          ├─ DecisionPolicy
          ├─ ApprovalService
          └─ WorkflowRepository
```

### Processing lifecycle

1. A client submits a work item with channel metadata and content.
2. The engine normalizes the input into a canonical payload.
3. A classification service derives structured outputs:
   - category
   - intent
   - urgency
   - confidence
   - proposed actions
4. Validation rules reject malformed outputs or unsafe action plans.
5. Policy evaluation determines one of three paths:
   - `auto_execute`
   - `awaiting_approval`
   - `rejected`
6. The workflow state is persisted through a repository abstraction.
7. Approval endpoints allow a reviewer to approve or deny gated work items.

## Use cases

- Support ticket triage and routing
- Shared inbox email processing
- Internal task enrichment and queue prioritization
- Agentic workflow demos with deterministic guardrails

## Project structure

```text
llm-ops-automation-engine/
├── app/
│   ├── api/
│   ├── core/
│   ├── fixtures/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   └── workflows/
├── tests/
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── Makefile
└── pyproject.toml
```

## Quickstart

### Local development

```bash
make install
cp .env.example .env
make run
```

Open `http://localhost:8000/docs`.

### Run tests

```bash
make test
```

### Lint

```bash
make lint
```

## API overview

### Health check

`GET /health`

### Create workflow item

`POST /api/v1/workflows/process`

Example request:

```json
{
  "source": "email",
  "requester": "ops@acme.io",
  "subject": "VPN access blocked for finance team",
  "content": "Three finance users lost access after the SSO rollout. Need help before payroll closes.",
  "labels": ["access", "finance"],
  "metadata": {
    "department": "finance",
    "region": "eu-central"
  }
}
```

Example response:

```json
{
  "workflow_id": "wf_...",
  "status": "awaiting_approval",
  "category": "access_request",
  "intent": "restore_access",
  "urgency": "high",
  "confidence": 0.84,
  "recommended_actions": [
    "verify_identity",
    "collect_impacted_users",
    "route_to_it_access_queue"
  ],
  "requires_human_approval": true,
  "approval_reason": "High urgency or elevated operational risk requires review."
}
```

### Review approval

- `POST /api/v1/workflows/{workflow_id}/approve`
- `POST /api/v1/workflows/{workflow_id}/reject`
- `GET /api/v1/workflows/{workflow_id}`
- `GET /api/v1/workflows`

## Approval policy

The default decision policy is intentionally conservative:

- Auto-execution when confidence is strong and risk is low
- Human approval when urgency is high, external communication is involved, or confidence is moderate
- Rejection when the action plan is unsafe or validation fails

This pattern mirrors real-world LLM operations systems, where structured outputs are useful only when wrapped in policy controls.

## Queue-ready design

The repository layer currently uses in-memory persistence for fast local iteration. Interfaces are designed to support a future swap to:

- Redis-backed queues
- Postgres persistence
- Background workers such as Celery, Dramatiq, or Arq
- Event-driven orchestration on cloud task runners

## Environment variables

See `.env.example`.

Key settings:

- `APP_NAME`
- `APP_ENV`
- `APP_HOST`
- `APP_PORT`
- `AUTO_APPROVAL_CONFIDENCE_THRESHOLD`
- `MANUAL_APPROVAL_CONFIDENCE_THRESHOLD`

## Sample data

Fixtures in `app/fixtures/` cover:

- urgent access email
- low-risk support ticket
- routine task backlog entry

## Roadmap ideas

- Pluggable LLM provider adapters
- Persistent audit logs
- Async background queue consumers
- SLA timers and escalations
- Role-based reviewer permissions
- Metrics and tracing

## License

MIT
