from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


IssueType = Literal["duplicate_payment", "idle_resource", "sla_risk"]
DecisionAction = Literal["refund", "shutdown", "reassign"]
IssueStatus = Literal["pending", "approved", "rejected", "executed"]


class AnalysisRequest(BaseModel):
    auto_mode: bool = False


class ActionRequest(BaseModel):
    action: Literal["approve", "reject"]


class DatasetPayload(BaseModel):
    transactions: list[dict[str, Any]]
    resources: list[dict[str, Any]]
    sla_tasks: list[dict[str, Any]]


class DatasetStats(BaseModel):
    transactions: int = 0
    resources: int = 0
    sla_tasks: int = 0


class Issue(BaseModel):
    id: str
    type: IssueType
    title: str
    description: str
    impact: float
    projected_savings: float
    confidence: float
    status: IssueStatus = "pending"
    reason: str
    rules_triggered: list[str] = Field(default_factory=list)
    decision: DecisionAction
    execution_result: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class AuditEntry(BaseModel):
    timestamp: str
    agent: str
    issue: str
    decision: str
    action: str
    result: str
    details: list[str] = Field(default_factory=list)


class Summary(BaseModel):
    total_leakage_detected: float
    total_savings: float
    at_risk_amount: float
    fixed_duplicate_payments: float
    saved_idle_resources: float
    prevented_sla_risk: float


class AnalysisResponse(BaseModel):
    dataset: DatasetPayload
    dataset_source: str
    dataset_stats: DatasetStats
    issues: list[Issue]
    audit_log: list[AuditEntry]
    summary: Summary
