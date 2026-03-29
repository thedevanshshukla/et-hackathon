from __future__ import annotations

from app.models import Issue
from app.services.audit import AuditAgent


class DecisionAgent:
    name = "Decision Agent"

    @staticmethod
    def recommend(issues: list[Issue]) -> list[Issue]:
        for issue in issues:
            AuditAgent.log(
                issue=issue.title,
                decision="suggested",
                action=issue.decision,
                result=f"Recommended {issue.decision} based on detected risk pattern.",
                details=[
                    f"Issue type: {issue.type}",
                    f"Recommended action: {issue.decision}",
                    f"Projected savings: {issue.projected_savings:.0f}",
                ],
            )
        return issues
