from app.models.schemas import ClassificationResult, ProcessRequest, SourceType, Urgency


class ClassificationService:
    def classify(self, request: ProcessRequest) -> ClassificationResult:
        content = f"{request.subject} {request.content}".lower()
        labels = {label.lower() for label in request.labels}

        if "access" in content or "vpn" in content or "login" in content:
            return ClassificationResult(
                category="access_request",
                intent="restore_access",
                urgency=Urgency.high if "payroll" in content or "urgent" in content else Urgency.medium,
                confidence=0.84,
                recommended_actions=[
                    "verify_identity",
                    "collect_impacted_users",
                    "route_to_it_access_queue",
                ],
                risk_flags=["privileged_system_touchpoint"],
                summary="Access issue affecting business users that needs IT verification and routing.",
            )

        if request.source is SourceType.email and ("invoice" in content or "payment" in content):
            return ClassificationResult(
                category="finance_email",
                intent="triage_finance_request",
                urgency=Urgency.high,
                confidence=0.78,
                recommended_actions=[
                    "verify_sender_context",
                    "route_to_finance_ops",
                    "request_supporting_documents",
                ],
                risk_flags=["external_communication"],
                summary="Finance-related email that should be reviewed before any customer-facing action.",
            )

        if request.source is SourceType.ticket and ("how to" in content or "reset" in content):
            return ClassificationResult(
                category="support_ticket",
                intent="send_standard_help_response",
                urgency=Urgency.low,
                confidence=0.94,
                recommended_actions=[
                    "send_help_center_article",
                    "offer_follow_up_if_unresolved",
                ],
                risk_flags=[],
                summary="Routine support request suited to a standard response path.",
            )

        if request.source is SourceType.task or "backlog" in labels or "backlog" in content:
            return ClassificationResult(
                category="task_enrichment",
                intent="prioritize_backlog_item",
                urgency=Urgency.medium,
                confidence=0.91,
                recommended_actions=[
                    "normalize_task_fields",
                    "assign_queue_priority",
                ],
                risk_flags=[],
                summary="Backlog task that can be enriched and prioritized automatically.",
            )

        return ClassificationResult(
            category="general_operations",
            intent="manual_triage",
            urgency=Urgency.medium,
            confidence=0.65,
            recommended_actions=["route_to_ops_triage"],
            risk_flags=["low_confidence"],
            summary="General operational request that needs manual triage.",
        )
