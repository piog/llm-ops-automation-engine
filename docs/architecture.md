# Architecture Notes

## Design goals

This project is structured as a practical operations automation backend rather than a single-file demo. The codebase is organized around clear responsibilities:

- `api/` exposes HTTP contracts
- `services/` handles classification, validation, policy, and review logic
- `workflows/` coordinates end-to-end processing
- `repositories/` abstracts persistence for future queue or database backends
- `models/` defines strict request, response, and workflow schemas

## Why structured outputs matter

Operational automation becomes brittle when free-form model output is passed directly into downstream systems. This project uses typed schemas to ensure that every work item results in:

- a category
- an intent
- a validated urgency level
- a bounded confidence score
- an action list constrained by safe prefixes

This keeps the control plane deterministic even if the future classifier is replaced with a live LLM.

## Human-in-the-loop control

The approval flow is designed for realistic enterprise settings:

- low-risk, high-confidence items can auto-execute
- medium-confidence or elevated-risk items wait for reviewer approval
- low-confidence items are rejected before action

The review endpoints act as the bridge between automation and accountable human oversight.

## Queue-readiness

The current repository is in-memory by design, which keeps the local developer experience fast. The abstraction layer allows straightforward migration to queue and persistence infrastructure such as Redis, Postgres, or a background worker system.
