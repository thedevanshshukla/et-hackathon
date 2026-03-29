from __future__ import annotations

from app.models import Issue
from app.services.audit import AuditAgent


class ExecutionAgent:
    name = "Execution Agent"

    @staticmethod
    def execute(issue: Issue) -> Issue:
        if issue.type == "duplicate_payment":
            issue.execution_result = "Refund processed"
        elif issue.type == "idle_resource":
            issue.execution_result = "Resource optimized"
        else:
            issue.execution_result = "SLA rerouted"

        issue.status = "executed"
        AuditAgent.log(
            issue=issue.title,
            decision="executed",
            action=issue.decision,
            result=f"{issue.execution_result} completed.",
            details=[
                f"Issue ID: {issue.id}",
                f"Savings realized: {issue.projected_savings:.0f}",
                f"Decision: {issue.decision}",
            ],
        )
        return issue
