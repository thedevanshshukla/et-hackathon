from __future__ import annotations

from app.models import AnalysisResponse, Issue
from app.services.analysis_agent import AnalysisAgent
from app.services.audit import AuditAgent
from app.services.data_agent import DataAgent
from app.services.decision_agent import DecisionAgent
from app.services.detection_agent import DetectionAgent
from app.services.execution_agent import ExecutionAgent
from app.store import state

AUTO_APPROVAL_CONFIDENCE_THRESHOLD = 0.90


def build_response() -> AnalysisResponse:
    return AnalysisResponse(
        dataset=state.dataset,
        dataset_source=state.dataset_source,
        dataset_stats=state.stats(),
        issues=state.issues,
        audit_log=state.audit_log,
        summary=state.summary(),
    )


def run_analysis(auto_mode: bool) -> AnalysisResponse:
    state.clear_analysis()
    DataAgent.load_and_clean()
    issues = DetectionAgent.detect(state.dataset)
    issues = AnalysisAgent.enrich(issues)
    issues = DecisionAgent.recommend(issues)
    state.issues = issues

    if auto_mode:
        auto_approve_remaining()

    return build_response()


def auto_approve_remaining() -> AnalysisResponse:
    approved_count = 0
    held_count = 0
    for issue in list(state.issues):
        if issue.status != "pending":
            continue
        if issue.confidence >= AUTO_APPROVAL_CONFIDENCE_THRESHOLD:
            approve_issue(issue.id, source="auto")
            approved_count += 1
        else:
            held_count += 1
            AuditAgent.log(
                issue=issue.title,
                decision="held",
                action="manual review",
                result="Issue held for manual review due to confidence threshold.",
                details=[
                    f"Issue ID: {issue.id}",
                    f"Confidence: {issue.confidence:.2f}",
                    f"Threshold: {AUTO_APPROVAL_CONFIDENCE_THRESHOLD:.2f}",
                ],
            )

    AuditAgent.log(
        issue="Auto Approval",
        decision="completed",
        action="policy pass",
        result=f"Auto-approval processed {approved_count} issue(s) and held {held_count} for review.",
        details=[
            f"Confidence threshold: {AUTO_APPROVAL_CONFIDENCE_THRESHOLD:.2f}",
            f"Approved now: {approved_count}",
            f"Still pending manual review: {held_count}",
        ],
    )
    return build_response()


def approve_issue(issue_id: str, source: str = "manual") -> Issue:
    issue = next(issue for issue in state.issues if issue.id == issue_id)
    if issue.status in {"rejected", "executed"}:
        return issue
    issue.status = "approved"
    result_message = "Manual approval received." if source == "manual" else (
        f"Auto-approved because confidence {issue.confidence:.2f} met the {AUTO_APPROVAL_CONFIDENCE_THRESHOLD:.2f} threshold."
    )
    AuditAgent.log(
        issue=issue.title,
        decision="approved",
        action=issue.decision,
        result=result_message,
        details=[
            f"Issue ID: {issue.id}",
            f"Confidence: {issue.confidence:.2f}",
            f"Projected savings: {issue.projected_savings:.0f}",
            f"Approval source: {source}",
        ],
    )
    return ExecutionAgent.execute(issue)


def reject_issue(issue_id: str) -> Issue:
    issue = next(issue for issue in state.issues if issue.id == issue_id)
    if issue.status in {"rejected", "executed"}:
        return issue
    issue.status = "rejected"
    AuditAgent.log(
        issue=issue.title,
        decision="rejected",
        action=issue.decision,
        result="Action declined by reviewer.",
        details=[
            f"Issue ID: {issue.id}",
            f"Confidence: {issue.confidence:.2f}",
            f"Projected savings: {issue.projected_savings:.0f}",
        ],
    )
    return issue
