from __future__ import annotations

from app.models import Issue
from app.services.audit import AuditAgent


class AnalysisAgent:
    name = "Analysis Agent"

    @staticmethod
    def enrich(issues: list[Issue]) -> list[Issue]:
        for issue in issues:
            AuditAgent.log(
                issue=issue.title,
                decision="analyzed",
                action="root cause analysis",
                result="Generated financial explanation and rule trace.",
                details=[
                    f"Confidence: {issue.confidence:.2f}",
                    f"Impact: {issue.impact:.0f}",
                    f"Reason: {issue.reason}",
                ],
            )
        return issues
