from __future__ import annotations

import json
from pathlib import Path

from app.models import AuditEntry, DatasetPayload, DatasetStats, Issue, Summary


class AppState:
    def __init__(self) -> None:
        self.data_path = Path(__file__).resolve().parent.parent / "data" / "mock_data.json"
        self.default_dataset = self._load_default_dataset()
        self.reset_to_default()

    def _load_default_dataset(self) -> DatasetPayload:
        raw = json.loads(self.data_path.read_text(encoding="utf-8"))
        return DatasetPayload(**raw)

    def reset_to_default(self) -> None:
        self.dataset = self.default_dataset.model_copy(deep=True)
        self.dataset_source = "Built-in mock dataset"
        self.clear_analysis()

    def clear_analysis(self) -> None:
        self.issues: list[Issue] = []
        self.audit_log: list[AuditEntry] = []

    def set_dataset(self, dataset: DatasetPayload, source: str) -> None:
        self.dataset = dataset
        self.dataset_source = source
        self.clear_analysis()

    def stats(self) -> DatasetStats:
        return DatasetStats(
            transactions=len(self.dataset.transactions),
            resources=len(self.dataset.resources),
            sla_tasks=len(self.dataset.sla_tasks),
        )

    def summary(self) -> Summary:
        resolved_statuses = {"approved", "executed"}

        total_leakage = sum(issue.impact for issue in self.issues)
        total_savings = sum(issue.projected_savings for issue in self.issues if issue.status in resolved_statuses)
        duplicate_saved = sum(
            issue.projected_savings
            for issue in self.issues
            if issue.type == "duplicate_payment" and issue.status in resolved_statuses
        )
        resource_saved = sum(
            issue.projected_savings
            for issue in self.issues
            if issue.type == "idle_resource" and issue.status in resolved_statuses
        )
        sla_saved = sum(
            issue.projected_savings
            for issue in self.issues
            if issue.type == "sla_risk" and issue.status in resolved_statuses
        )
        remaining_at_risk = max(total_leakage - total_savings, 0.0)

        return Summary(
            total_leakage_detected=total_leakage,
            total_savings=total_savings,
            at_risk_amount=remaining_at_risk,
            fixed_duplicate_payments=duplicate_saved,
            saved_idle_resources=resource_saved,
            prevented_sla_risk=sla_saved,
        )


state = AppState()
