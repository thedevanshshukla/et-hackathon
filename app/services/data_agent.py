from __future__ import annotations

from app.models import DatasetPayload
from app.services.audit import AuditAgent
from app.store import state


class DataAgent:
    name = "Data Agent"

    @staticmethod
    def load_and_clean() -> DatasetPayload:
        dataset = state.dataset
        AuditAgent.log(
            issue="Dataset",
            decision="load",
            action="ingest",
            result=f"Prepared {len(dataset.transactions)} transactions, {len(dataset.resources)} resources, and {len(dataset.sla_tasks)} SLA tasks.",
            details=[
                f"Source: {state.dataset_source}",
                f"Transactions: {len(dataset.transactions)}",
                f"Resources: {len(dataset.resources)}",
                f"SLA tasks: {len(dataset.sla_tasks)}",
            ],
        )
        return dataset
