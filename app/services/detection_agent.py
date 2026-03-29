from __future__ import annotations

from app.models import DatasetPayload, Issue
from app.services.audit import AuditAgent


class DetectionAgent:
    name = "Detection Agent"

    @staticmethod
    def detect(dataset: DatasetPayload) -> list[Issue]:
        issues: list[Issue] = []
        duplicate_count = 0
        idle_count = 0
        sla_count = 0

        seen_transactions: dict[tuple[str, str, float], dict] = {}
        for transaction in dataset.transactions:
            key = (transaction["vendor"], transaction["invoice"], transaction["amount"])
            if key in seen_transactions:
                original = seen_transactions[key]
                duplicate_count += 1
                issue = Issue(
                    id=f"dup-{duplicate_count}",
                    type="duplicate_payment",
                    title="Duplicate Payment Detected",
                    description=f"{transaction['vendor']} invoice {transaction['invoice']} appears twice.",
                    impact=float(transaction["amount"]),
                    projected_savings=float(transaction["amount"]),
                    confidence=0.98,
                    reason=(
                        f"Invoice {transaction['invoice']} from {transaction['vendor']} matched on vendor, invoice ID, and amount across payments {original['id']} and {transaction['id']}."
                    ),
                    rules_triggered=["same vendor", "same invoice ID", "same amount"],
                    decision="refund",
                    details={"original": original, "duplicate": transaction},
                )
                issues.append(issue)
                AuditAgent.log(
                    issue=issue.title,
                    decision="detected",
                    action="rule evaluation",
                    result=f"Duplicate payment found for {transaction['vendor']} {transaction['invoice']}.",
                    details=[
                        f"Original payment ID: {original['id']}",
                        f"Duplicate payment ID: {transaction['id']}",
                        f"Impact: {issue.impact:.0f}",
                        f"Confidence: {issue.confidence:.2f}",
                    ],
                )
            else:
                seen_transactions[key] = transaction

        for resource in dataset.resources:
            if resource["utilization"] < 0.4:
                waste = (1 - resource["utilization"]) * resource["cost"]
                idle_count += 1
                issue = Issue(
                    id=f"idle-{idle_count}",
                    type="idle_resource",
                    title="Idle Resource Waste",
                    description=f"{resource['name']} is underutilized and draining budget.",
                    impact=float(waste),
                    projected_savings=float(waste),
                    confidence=0.91,
                    reason=(
                        f"{resource['name']} utilization is {int(resource['utilization'] * 100)}%, which is below the 40% threshold. Waste computed as (1 - {resource['utilization']}) x {resource['cost']} = {waste:.0f}."
                    ),
                    rules_triggered=["utilization below 40%", "shutdown candidate"],
                    decision="shutdown",
                    details=resource,
                )
                issues.append(issue)
                AuditAgent.log(
                    issue=issue.title,
                    decision="detected",
                    action="rule evaluation",
                    result=f"Idle resource found: {resource['name']} at {int(resource['utilization'] * 100)}% utilization.",
                    details=[
                        f"Resource cost: {resource['cost']:.0f}",
                        f"Estimated waste: {issue.impact:.0f}",
                        f"Confidence: {issue.confidence:.2f}",
                    ],
                )

        for task in dataset.sla_tasks:
            remaining_work = 100 - task["progress"]
            if task["deadline_hours"] <= 4 and remaining_work >= 30:
                probability = 0.8
                expected_loss = probability * task["penalty"]
                sla_count += 1
                issue = Issue(
                    id=f"sla-{sla_count}",
                    type="sla_risk",
                    title="SLA Breach Risk",
                    description=f"{task['task']} is likely to miss the deadline without intervention.",
                    impact=float(expected_loss),
                    projected_savings=float(expected_loss),
                    confidence=0.88,
                    reason=(
                        f"{task['task']} has {remaining_work}% work remaining with only {task['deadline_hours']} hours left. Expected loss = {probability} x {task['penalty']} = {expected_loss:.0f}."
                    ),
                    rules_triggered=["deadline near", "work remaining high"],
                    decision="reassign",
                    details={**task, "probability": probability, "remaining_work": remaining_work},
                )
                issues.append(issue)
                AuditAgent.log(
                    issue=issue.title,
                    decision="detected",
                    action="rule evaluation",
                    result=f"SLA risk found for {task['task']} with {task['deadline_hours']}h remaining.",
                    details=[
                        f"Progress: {task['progress']}%",
                        f"Expected loss: {issue.impact:.0f}",
                        f"Confidence: {issue.confidence:.2f}",
                    ],
                )

        return issues
