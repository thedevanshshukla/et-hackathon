from __future__ import annotations

from datetime import datetime

from app.models import AuditEntry
from app.store import state


class AuditAgent:
    name = "Audit Agent"

    @staticmethod
    def log(issue: str, decision: str, action: str, result: str, details: list[str] | None = None) -> None:
        entry = AuditEntry(
            timestamp=datetime.now().strftime("%H:%M:%S"),
            agent=AuditAgent.name,
            issue=issue,
            decision=decision,
            action=action,
            result=result,
            details=details or [],
        )
        state.audit_log.append(entry)
