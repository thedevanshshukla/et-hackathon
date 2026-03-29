const state = {
  dataset: null,
  issues: [],
  auditLog: [],
  summary: null,
  datasetSource: "Built-in mock dataset",
  datasetStats: { transactions: 0, resources: 0, sla_tasks: 0 },
  scenarios: [],
};

const AUTO_APPROVAL_THRESHOLD = 0.9;
const ISSUE_COLORS = {
  duplicate_payment: "linear-gradient(90deg, #6ea8fe, #4f6ddf)",
  idle_resource: "linear-gradient(90deg, #34d399, #0f9f74)",
  sla_risk: "linear-gradient(90deg, #fbbf24, #f59e0b)",
};

const formatINR = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value || 0);

const loadBtn = document.getElementById("loadBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const autoApproveBtn = document.getElementById("autoApproveBtn");
const loadScenarioBtn = document.getElementById("loadScenarioBtn");
const uploadBtn = document.getElementById("uploadBtn");
const autoMode = document.getElementById("autoMode");
const fileInput = document.getElementById("fileInput");
const scenarioSelect = document.getElementById("scenarioSelect");
const scenarioDescription = document.getElementById("scenarioDescription");
const uploadStatus = document.getElementById("uploadStatus");
const issuesList = document.getElementById("issuesList");
const auditLog = document.getElementById("auditLog");
const issueTemplate = document.getElementById("issueTemplate");
const auditTemplate = document.getElementById("auditTemplate");

async function request(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }
  return response.json();
}

async function uploadFiles(files) {
  const formData = new FormData();
  Array.from(files).forEach((file) => formData.append("files", file));
  const response = await fetch("/api/upload", {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(error.detail || "Upload failed");
  }
  return response.json();
}

function updateSummary(summary) {
  document.getElementById("leakageValue").textContent = formatINR(summary.total_leakage_detected);
  document.getElementById("savingsValue").textContent = formatINR(summary.total_savings);
  document.getElementById("riskValue").textContent = formatINR(summary.at_risk_amount);
  document.getElementById("duplicateSaved").textContent = formatINR(summary.fixed_duplicate_payments);
  document.getElementById("idleSaved").textContent = formatINR(summary.saved_idle_resources);
  document.getElementById("slaSaved").textContent = formatINR(summary.prevented_sla_risk);
  document.getElementById("totalSaved").textContent = formatINR(summary.total_savings);
}

function updateDatasetMeta(source, stats) {
  document.getElementById("datasetBadge").textContent = source;
  document.getElementById("transactionCount").textContent = stats.transactions;
  document.getElementById("resourceCount").textContent = stats.resources;
  document.getElementById("slaCount").textContent = stats.sla_tasks;
}

function computePriority(issue, maxImpact) {
  const impactWeight = maxImpact > 0 ? (issue.impact / maxImpact) * 52 : 0;
  const confidenceWeight = issue.confidence * 28;
  let urgencyWeight = 10;
  if (issue.type === "sla_risk") {
    const deadlineHours = issue.details.deadline_hours || 24;
    urgencyWeight += Math.max(0, 12 - deadlineHours) * 2.2;
  } else if (issue.type === "duplicate_payment") {
    urgencyWeight += 14;
  } else if (issue.type === "idle_resource") {
    urgencyWeight += 9;
  }
  return Math.min(100, Math.round(impactWeight + confidenceWeight + urgencyWeight));
}

function priorityLabel(score) {
  if (score >= 85) return "Critical";
  if (score >= 70) return "High";
  if (score >= 55) return "Medium";
  if (score >= 40) return "Low";
  return "Very Low";
}

function sortedIssues(issues) {
  const maxImpact = Math.max(...issues.map((issue) => issue.impact), 0);
  return [...issues]
    .map((issue) => ({ ...issue, priorityScore: computePriority(issue, maxImpact) }))
    .sort((a, b) => b.priorityScore - a.priorityScore || b.impact - a.impact);
}

function renderAudit(entries) {
  auditLog.innerHTML = "";
  if (!entries.length) {
    auditLog.innerHTML = '<div class="empty-state">Audit entries will appear here after the first analysis run.</div>';
    return;
  }

  entries.forEach((entry) => {
    const fragment = auditTemplate.content.cloneNode(true);
    fragment.querySelector(".audit-summary").textContent = `[${entry.timestamp}] ${entry.issue} - ${entry.result}`;
    fragment.querySelector(".audit-meta").textContent = `${entry.decision} | ${entry.action}`;
    const detailBody = fragment.querySelector(".audit-detail-body");
    const detailLines = [`Agent: ${entry.agent}`, `Decision: ${entry.decision}`, `Action: ${entry.action}`];
    (entry.details || []).forEach((item) => detailLines.push(item));
    detailLines.forEach((line) => {
      const node = document.createElement("div");
      node.className = "audit-detail-line";
      node.textContent = line;
      detailBody.appendChild(node);
    });
    auditLog.appendChild(fragment);
  });
}

function renderIssues(issues) {
  document.getElementById("issueCount").textContent = `${issues.length} issue${issues.length === 1 ? "" : "s"}`;
  issuesList.innerHTML = "";

  if (!issues.length) {
    issuesList.className = "issues-list empty-state";
    issuesList.textContent = "No issues detected yet. Run AI analysis to populate the decision queue.";
    return;
  }

  issuesList.className = "issues-list";
  sortedIssues(issues).forEach((issue) => {
    const fragment = issueTemplate.content.cloneNode(true);
    fragment.querySelector(".issue-title").textContent = issue.title;
    fragment.querySelector(".issue-description").textContent = issue.description;
    fragment.querySelector(".issue-impact").textContent = formatINR(issue.impact);
    fragment.querySelector(".issue-confidence").textContent = `${Math.round(issue.confidence * 100)}%`;
    fragment.querySelector(".issue-decision").textContent = issue.decision;
    fragment.querySelector(".issue-reason").textContent = issue.reason;
    fragment.querySelector(".status-pill").textContent = issue.status;
    fragment.querySelector(".priority-pill").textContent = priorityLabel(issue.priorityScore);

    const note = fragment.querySelector(".execution-note");
    if (issue.execution_result) {
      note.textContent = issue.execution_result;
    } else if (issue.status === "rejected") {
      note.textContent = "Rejected and removed from automatic execution.";
    } else if (issue.confidence < AUTO_APPROVAL_THRESHOLD) {
      note.textContent = `Manual review required below ${Math.round(AUTO_APPROVAL_THRESHOLD * 100)}% confidence.`;
    } else {
      note.textContent = `Eligible for auto-approval at ${Math.round(AUTO_APPROVAL_THRESHOLD * 100)}% confidence.`;
    }

    const rulesWrap = fragment.querySelector(".rules-wrap");
    issue.rules_triggered.forEach((rule) => {
      const chip = document.createElement("span");
      chip.className = "rule-chip";
      chip.textContent = rule;
      rulesWrap.appendChild(chip);
    });

    const approveBtn = fragment.querySelector(".approve-btn");
    const rejectBtn = fragment.querySelector(".reject-btn");
    const isFinal = issue.status === "executed" || issue.status === "rejected";
    approveBtn.disabled = isFinal;
    rejectBtn.disabled = isFinal;

    approveBtn.addEventListener("click", async () => {
      approveBtn.disabled = true;
      approveBtn.textContent = "Executing...";
      await handleIssueAction(issue.id, "approve");
    });

    rejectBtn.addEventListener("click", async () => {
      rejectBtn.disabled = true;
      rejectBtn.textContent = "Updating...";
      await handleIssueAction(issue.id, "reject");
    });

    issuesList.appendChild(fragment);
  });
}

function renderBars(containerId, rows) {
  const container = document.getElementById(containerId);
  container.innerHTML = "";
  if (!rows.length) {
    container.className = "metric-chart empty-chart";
    container.textContent = containerId === "categoryChart"
      ? "Run analysis to visualize leakage concentration."
      : "Charts will update after the first analysis run.";
    return;
  }

  container.className = "metric-chart";
  const maxValue = Math.max(...rows.map((row) => row.value), 1);
  rows.forEach((row) => {
    const wrap = document.createElement("div");
    wrap.className = "chart-row";
    wrap.innerHTML = `<div class="chart-label-line"><span>${row.label}</span><strong>${row.display}</strong></div>`;
    const track = document.createElement("div");
    track.className = "chart-bar-track";
    const fill = document.createElement("div");
    fill.className = "chart-bar-fill";
    const ratio = typeof row.ratio === "number"
      ? row.ratio
      : Math.max(0, Math.min(1, row.value / maxValue));
    const targetWidth = `${Math.max(0, Math.min(100, ratio * 100))}%`;
    fill.style.width = "0%";
    fill.style.background = row.color;
    fill.dataset.targetWidth = targetWidth;
    track.appendChild(fill);
    wrap.appendChild(track);
    container.appendChild(wrap);
    requestAnimationFrame(() => {
      fill.style.width = fill.dataset.targetWidth;
    });
  });
}

function renderBriefing(issues, summary) {
  const ordered = sortedIssues(issues);
  const autoEligible = issues.filter((issue) => issue.status === "pending" && issue.confidence >= AUTO_APPROVAL_THRESHOLD).length;
  const manualReview = issues.filter((issue) => issue.status === "pending" && issue.confidence < AUTO_APPROVAL_THRESHOLD).length;
  const executed = issues.filter((issue) => issue.status === "executed").length;
  const highestPriority = ordered[0];
  const topDriver = highestPriority?.type ? highestPriority.type.replaceAll("_", " ") : "no driver yet";

  document.getElementById("autoEligibleCount").textContent = String(autoEligible);
  document.getElementById("manualReviewCount").textContent = String(manualReview);
  document.getElementById("executedCount").textContent = String(executed);
  document.getElementById("highestPriorityLabel").textContent = highestPriority ? priorityLabel(highestPriority.priorityScore) : "None";

  if (!issues.length) {
    document.getElementById("briefingHeadline").textContent = "Load a preset or upload files to generate an executive summary.";
    document.getElementById("briefingNarrative").textContent = "AutoCFO will summarize leak concentration, automation eligibility, and the best next action for the demo walkthrough.";
    return;
  }

  document.getElementById("briefingHeadline").textContent = `Detected ${issues.length} issues with ${formatINR(summary.total_leakage_detected)} exposure and ${formatINR(summary.at_risk_amount)} still at risk.`;
  document.getElementById("briefingNarrative").textContent = highestPriority
    ? `Top driver is ${topDriver}. Highest-priority move is ${highestPriority.decision} on ${highestPriority.title.toLowerCase()} to unlock ${formatINR(highestPriority.projected_savings)} in potential recovery.`
    : "Analysis complete and ready for action.";
}

function renderCharts(issues, summary) {
  if (!issues.length) {
    renderBars("categoryChart", []);
    renderBars("readinessChart", []);
    return;
  }

  const categoryBuckets = {
    duplicate_payment: 0,
    idle_resource: 0,
    sla_risk: 0,
  };
  issues.forEach((issue) => {
    categoryBuckets[issue.type] += issue.impact;
  });

  renderBars("categoryChart", [
    { label: "Duplicate payments", value: categoryBuckets.duplicate_payment, display: formatINR(categoryBuckets.duplicate_payment), color: ISSUE_COLORS.duplicate_payment },
    { label: "Idle resources", value: categoryBuckets.idle_resource, display: formatINR(categoryBuckets.idle_resource), color: ISSUE_COLORS.idle_resource },
    { label: "SLA risks", value: categoryBuckets.sla_risk, display: formatINR(categoryBuckets.sla_risk), color: ISSUE_COLORS.sla_risk },
  ].filter((row) => row.value > 0));

  const autoEligible = issues.filter((issue) => issue.status === "pending" && issue.confidence >= AUTO_APPROVAL_THRESHOLD).length;
  const manualReview = issues.filter((issue) => issue.status === "pending" && issue.confidence < AUTO_APPROVAL_THRESHOLD).length;
  const executed = issues.filter((issue) => issue.status === "executed").length;
  const totalExposure = Math.max(summary.total_leakage_detected || 0, 1);
  const totalIssues = Math.max(issues.length, 1);

  renderBars("readinessChart", [
    {
      label: "Savings realized",
      value: summary.total_savings,
      ratio: summary.total_savings / totalExposure,
      display: formatINR(summary.total_savings),
      color: "linear-gradient(90deg, #34d399, #059669)",
    },
    {
      label: "Still at risk",
      value: summary.at_risk_amount,
      ratio: summary.at_risk_amount / totalExposure,
      display: formatINR(summary.at_risk_amount),
      color: "linear-gradient(90deg, #fbbf24, #f59e0b)",
    },
    {
      label: "Auto-eligible queue",
      value: autoEligible,
      ratio: autoEligible / totalIssues,
      display: `${autoEligible} issue(s)`,
      color: "linear-gradient(90deg, #6ea8fe, #4f6ddf)",
    },
    {
      label: "Manual review queue",
      value: manualReview,
      ratio: manualReview / totalIssues,
      display: `${manualReview} issue(s)`,
      color: "linear-gradient(90deg, #9b8cff, #7c5cff)",
    },
    {
      label: "Executed actions",
      value: executed,
      ratio: executed / totalIssues,
      display: `${executed} issue(s)`,
      color: "linear-gradient(90deg, #34d399, #10b981)",
    },
  ]);
}

function updateScenarioDescription() {
  const selected = state.scenarios.find((scenario) => scenario.id === scenarioSelect.value);
  scenarioDescription.textContent = selected ? selected.description : "Choose a preset to preview what it contains.";
}

function populateScenarios(scenarios) {
  state.scenarios = scenarios;
  scenarioSelect.innerHTML = "";
  scenarios.forEach((scenario) => {
    const option = document.createElement("option");
    option.value = scenario.id;
    option.textContent = scenario.label;
    scenarioSelect.appendChild(option);
  });
  updateScenarioDescription();
}

function sync(payload) {
  state.dataset = payload.dataset;
  state.issues = payload.issues;
  state.auditLog = payload.audit_log;
  state.summary = payload.summary;
  state.datasetSource = payload.dataset_source;
  state.datasetStats = payload.dataset_stats;
  updateSummary(payload.summary);
  updateDatasetMeta(payload.dataset_source, payload.dataset_stats);
  renderIssues(payload.issues);
  renderAudit(payload.audit_log);
  renderBriefing(payload.issues, payload.summary);
  renderCharts(payload.issues, payload.summary);
}

async function handleIssueAction(issueId, action) {
  const payload = await request(`/api/issues/${issueId}`, {
    method: "POST",
    body: JSON.stringify({ action }),
  });
  sync(payload);
  uploadStatus.textContent = action === "approve"
    ? `Issue executed. Remaining at risk: ${formatINR(payload.summary.at_risk_amount)}.`
    : `Issue rejected. Remaining at risk: ${formatINR(payload.summary.at_risk_amount)}.`;
}

scenarioSelect.addEventListener("change", updateScenarioDescription);

loadBtn.addEventListener("click", async () => {
  loadBtn.disabled = true;
  loadBtn.textContent = "Loading...";
  uploadStatus.textContent = "Loading the built-in dataset...";
  try {
    const payload = await request("/api/dataset");
    sync(payload);
    fileInput.value = "";
    uploadStatus.textContent = "Default dataset loaded.";
  } catch (error) {
    uploadStatus.textContent = error.message;
  } finally {
    loadBtn.disabled = false;
    loadBtn.textContent = "Load Default Dataset";
  }
});

loadScenarioBtn.addEventListener("click", async () => {
  loadScenarioBtn.disabled = true;
  loadScenarioBtn.textContent = "Loading Preset...";
  try {
    const payload = await request(`/api/scenarios/${scenarioSelect.value}`, { method: "POST" });
    sync(payload);
    fileInput.value = "";
    uploadStatus.textContent = `Preset loaded: ${payload.dataset_source}`;
  } catch (error) {
    uploadStatus.textContent = error.message;
  } finally {
    loadScenarioBtn.disabled = false;
    loadScenarioBtn.textContent = "Load Preset";
  }
});

uploadBtn.addEventListener("click", async () => {
  if (!fileInput.files.length) {
    uploadStatus.textContent = "Choose one or more CSV or PDF files first.";
    return;
  }

  uploadBtn.disabled = true;
  uploadBtn.textContent = "Uploading...";
  uploadStatus.textContent = `Uploading ${fileInput.files.length} file(s)...`;
  try {
    const payload = await uploadFiles(fileInput.files);
    sync(payload);
    uploadStatus.textContent = `Upload complete. Active source: ${payload.dataset_source}`;
  } catch (error) {
    uploadStatus.textContent = error.message;
  } finally {
    uploadBtn.disabled = false;
    uploadBtn.textContent = "Upload Files";
  }
});

analyzeBtn.addEventListener("click", async () => {
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing...";
  try {
    const payload = await request("/api/analyze", {
      method: "POST",
      body: JSON.stringify({ auto_mode: autoMode.checked }),
    });
    sync(payload);
    uploadStatus.textContent = autoMode.checked
      ? `Analysis complete. Auto Mode executed issues at or above ${Math.round(AUTO_APPROVAL_THRESHOLD * 100)}% confidence.`
      : `Analysis complete. Manual review queue is ready.`;
  } catch (error) {
    uploadStatus.textContent = error.message;
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Run AI Analysis";
  }
});

autoApproveBtn.addEventListener("click", async () => {
  autoApproveBtn.disabled = true;
  autoApproveBtn.textContent = "Applying Policy...";
  try {
    const payload = await request("/api/auto-approve", { method: "POST" });
    sync(payload);
    uploadStatus.textContent = `Auto-approval policy applied to remaining issues at ${Math.round(AUTO_APPROVAL_THRESHOLD * 100)}% confidence.`;
  } catch (error) {
    uploadStatus.textContent = error.message;
  } finally {
    autoApproveBtn.disabled = false;
    autoApproveBtn.textContent = "Auto Approve Remaining";
  }
});

async function init() {
  try {
    const scenarioResponse = await request("/api/scenarios");
    populateScenarios(scenarioResponse.scenarios || []);
  } catch (error) {
    uploadStatus.textContent = error.message;
  }
  renderAudit([]);
  updateSummary({
    total_leakage_detected: 0,
    total_savings: 0,
    at_risk_amount: 0,
    fixed_duplicate_payments: 0,
    saved_idle_resources: 0,
    prevented_sla_risk: 0,
  });
  updateDatasetMeta("Built-in mock dataset", { transactions: 0, resources: 0, sla_tasks: 0 });
  renderBriefing([], { total_leakage_detected: 0, at_risk_amount: 0 });
  renderCharts([], { total_savings: 0, at_risk_amount: 0 });
}

init();
