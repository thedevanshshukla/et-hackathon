# AutoCFO Demo Overview

## 1. What AutoCFO Is

AutoCFO is an AI-driven enterprise cost intelligence and autonomous action system.

In simple words, it acts like a finance and operations control layer that does more than show charts. It looks at business data, finds waste or risk, explains why it matters, shows the money involved, recommends what to do, and can execute approved actions while keeping a complete audit trail.

This makes it different from a normal dashboard. A normal dashboard tells you what happened. AutoCFO is designed to help decide what should happen next.

## 2. Why We Built It

Enterprises lose money in many invisible ways:

- duplicate payments to vendors
- underused infrastructure still generating costs
- SLA breaches that create penalties
- slow manual review cycles that delay action

These problems are expensive because they are usually discovered late, handled across different teams, and tracked in disconnected tools.

AutoCFO was built to solve that gap:

- continuously inspect operational and financial data
- detect cost leakage early
- quantify impact with clear math
- recommend actions instead of only reporting issues
- work inside approval workflows
- create a complete trace of what the system saw, suggested, and executed

## 3. The Core Idea in Layman Terms

Think of AutoCFO as a smart control room:

1. It reads the company data.
2. It spots money leaks or upcoming penalties.
3. It explains the reason.
4. It calculates how much money is being lost or could be saved.
5. It proposes a fix.
6. A user can approve or reject the fix.
7. If approved, it simulates the action and updates the savings.
8. Everything is logged in an audit trail.

## 4. What This Demo Already Does

The current demo already supports:

- loading built-in data
- uploading CSV files
- uploading PDF files with extractable text records
- loading demo presets instantly
- analyzing mixed datasets containing transactions, resources, and SLA tasks
- detecting multiple issue types
- calculating financial impact
- ranking issues by priority category
- manual approval and rejection
- auto-approval based on confidence threshold
- execution simulation
- executive summary generation
- charts for exposure and readiness
- full audit trail with expandable details

## 5. Problem Types the Demo Detects

### 5.1 Duplicate Payments

The system checks for:

- same vendor
- same invoice ID
- same amount

If those conditions match across multiple rows, it flags a duplicate payment.

Financial logic:

- loss = duplicate payment amount

Suggested action:

- refund

### 5.2 Idle Resources

The system checks whether:

- utilization is below 40%

If a server or resource is not being used enough, it is flagged as cost waste.

Financial logic:

- waste = (1 - utilization) x cost

Suggested action:

- shutdown

### 5.3 SLA Risk

The system checks whether:

- deadline is near
- remaining work is still high

If a task is likely to miss its SLA, it is flagged before the penalty lands.

Financial logic:

- expected loss = probability x penalty

Suggested action:

- reassign

## 6. The Multi-Agent Structure

The demo simulates a multi-agent enterprise workflow.

### 6.1 Data Agent

Role:

- loads and prepares the active dataset

Plain-English meaning:

- this is the intake agent that gets the data ready for use

### 6.2 Detection Agent

Role:

- scans the data and identifies anomalies or leakage

Plain-English meaning:

- this is the problem-finding agent

### 6.3 Analysis Agent

Role:

- explains root cause and financial context

Plain-English meaning:

- this is the "why did this happen" agent

### 6.4 Decision Agent

Role:

- maps each issue to a corrective action

Plain-English meaning:

- this is the action-recommendation agent

### 6.5 Execution Agent

Role:

- simulates approved actions

Plain-English meaning:

- this is the "do the approved thing" agent

### 6.6 Audit Agent

Role:

- logs every important event

Plain-English meaning:

- this is the compliance and traceability agent

## 7. How the Data Intake Works

The demo supports several forms of input.

### 7.1 Built-In Default Dataset

The app can load a built-in mock dataset instantly for quick testing.

### 7.2 File Uploads

Users can upload:

- CSV files
- PDF files

### 7.3 Mixed Data in One File

The system supports:

- one file per dataset type
- multiple files uploaded together
- a single mixed CSV using `record_type`
- a single mixed CSV using sections such as `[transactions]`, `[resources]`, and `[sla_tasks]`

This is important because in real enterprise environments, input is rarely uniform.

## 8. What Demo Presets Mean

A demo preset is simply a ready-made sample dataset loader.

It exists to make the demo faster and smoother.

Instead of manually uploading files every time, the presenter can choose a preset like:

- Default Demo
- Alpha Recovery
- Beta Risk Spike
- Gamma Enterprise
- Mixed Master Records
- Mixed Master Sections

When a preset is loaded:

- the preset dataset becomes the active source
- the analysis flow remains exactly the same
- uploads still continue to work normally

So a demo preset is not a new AI mode. It is only a one-click data loading shortcut.

## 9. Approval Logic

The demo supports both manual and automatic action handling.

### 9.1 Manual Approval

Each issue has:

- Approve Action
- Reject

### 9.2 Auto Mode During Analysis

If Auto Mode is enabled before analysis:

- the system evaluates detected issues after analysis
- issues at or above the confidence threshold are auto-approved
- lower-confidence issues stay in manual review

### 9.3 Auto Approve Remaining

After analysis, the user can also click:

- Auto Approve Remaining

This applies the same confidence policy only to the remaining pending issues.

This is useful when:

- the user manually approves a few important items first
- then wants the system to approve the rest of the safe items

### 9.4 Confidence Threshold

Current rule:

- confidence >= 90% -> auto-approved
- confidence < 90% -> manual review

## 10. Priority System

The system also ranks issues by business priority.

Visible labels are:

- Critical
- High
- Medium
- Low
- Very Low

This is not the same as confidence.

Confidence tells us how certain the detection is.
Priority tells us how urgent or important the issue is to act on.

Priority is derived from:

- financial impact
- confidence
- urgency by issue type
- deadline pressure for SLA issues

This helps the queue look like a real enterprise triage view rather than a flat list.

## 11. Financial Logic

The demo is designed to show measurable business impact.

For each issue, AutoCFO calculates:

- issue impact
- projected savings
- total leakage detected
- total savings realized
- amount still at risk

The current behavior is:

- Detected Leakage stays as the baseline exposure for the run
- Total Savings grows as actions are executed
- At Risk Amount falls as issues are resolved

This gives judges a very clear business story:

- how much was found
- how much was recovered
- how much risk still remains

## 12. Executive Briefing

The dashboard now includes an executive briefing section.

Its purpose is to summarize the run in business language:

- total issues found
- detected exposure
- risk still open
- auto-eligible items
- manual review count
- executed actions
- highest priority category

This is especially useful in a demo because it gives a quick decision-maker view before drilling into the details.

## 13. Visual Analytics

The dashboard includes lightweight charts for:

### 13.1 Leakage Mix

Shows how much of the detected exposure is coming from:

- duplicate payments
- idle resources
- SLA risks

### 13.2 Action Readiness

Shows:

- savings realized
- still at risk
- auto-eligible queue size
- manual review queue size
- executed actions

These charts help tell the story visually without adding heavy analytics complexity.

## 14. Audit Trail

The audit panel is designed to stay clean and executive-friendly.

### 14.1 What It Shows

Each log row shows:

- timestamp
- issue or workflow event
- result
- action metadata

### 14.2 Expandable Details

Each audit row can expand to show:

- agent name
- decision
- action
- confidence
- issue ID
- savings
- threshold reason
- execution result

This makes the audit trail useful for both:

- non-technical viewers who want simple one-line logs
- technical reviewers who want traceability

## 15. Frontend Components

The demo frontend includes the following major UI blocks.

### 15.1 Brand Hero

Purpose:

- establish AutoCFO as a SaaS-style product
- communicate policy and controls immediately

Contains:

- AutoCFO brand lockup
- motion layer
- auto mode toggle
- main action buttons

### 15.2 Summary Cards

Purpose:

- show the most important business numbers first

Contains:

- Detected Leakage
- Total Savings
- At Risk Amount

### 15.3 Demo Presets Panel

Purpose:

- load ready-made datasets instantly for the demo

### 15.4 Executive Briefing Panel

Purpose:

- explain the run in a CFO-friendly summary

### 15.5 Charts

Purpose:

- visualize category concentration and workflow readiness

### 15.6 Data Intake Panel

Purpose:

- handle uploads and sample access

### 15.7 Decision Queue

Purpose:

- display detected issues, reasoning, confidence, priority, and action controls

### 15.8 Execution Outcomes Panel

Purpose:

- summarize category-wise savings

### 15.9 Audit Trail Panel

Purpose:

- provide traceability for the entire lifecycle

## 16. Backend Components

The backend is modular and separated by responsibility.

### 16.1 `app/main.py`

Handles:

- routing
- file serving
- API endpoints
- sample library routes
- preset routes

### 16.2 `app/models.py`

Defines:

- request models
- issue model
- audit model
- response model
- summary model

### 16.3 `app/store.py`

Handles:

- active dataset
- in-memory issue state
- current audit history
- summary calculation

### 16.4 `app/services/upload_parser.py`

Handles:

- CSV parsing
- mixed CSV parsing
- section-based file parsing
- PDF parsing
- dataset aggregation

### 16.5 `app/services/scenario_loader.py`

Handles:

- demo preset definitions
- preset listing
- preset loading

### 16.6 `app/services/detection_agent.py`

Handles:

- duplicate detection
- idle resource detection
- SLA risk detection

### 16.7 `app/services/orchestrator.py`

Handles:

- end-to-end analysis flow
- approval workflow
- auto-approval policy
- execution handoff

### 16.8 Other Services

- `audit.py`
- `data_agent.py`
- `analysis_agent.py`
- `decision_agent.py`
- `execution_agent.py`

These keep the architecture easy to extend later.

## 17. Solution Architecture Overview

AutoCFO is organized as a layered decision system.

At the top is the user-facing dashboard where a business user uploads data, runs analysis, reviews issues, approves actions, and monitors savings.

Below that is the API and orchestration layer, which receives requests from the UI, coordinates the agent flow, applies policy rules, and returns structured results.

Below that is the intelligence layer, which includes the simulated agents:

- Data Agent
- Detection Agent
- Analysis Agent
- Decision Agent
- Execution Agent
- Audit Agent

At the base is the data layer, which in the current demo is composed of:

- built-in mock data
- uploaded CSV files
- uploaded PDF files
- demo preset files
- in-memory runtime state

The architecture is intentionally modular so that the current demo logic can later be replaced by real connectors, databases, and enterprise workflow integrations without redesigning the entire product.

## 18. End-to-End Workflow

The product flow is designed to be easy to explain in a demo and easy to scale later.

### 18.1 Step 1: Data Intake

The user provides data through one of the following:

- built-in dataset
- uploaded files
- demo preset

The Data Agent and upload parser normalize the input into a unified internal structure.

### 18.2 Step 2: Issue Detection

The Detection Agent scans the normalized dataset and identifies:

- duplicate payments
- idle resources
- SLA risks

Each issue is assigned:

- a unique issue ID
- an impact value
- a confidence score
- a priority category

### 18.3 Step 3: Root-Cause Analysis

The Analysis Agent explains why the issue was flagged, what rules were triggered, and what business condition created the risk or waste.

### 18.4 Step 4: Decision Recommendation

The Decision Agent maps each issue to a suggested corrective action:

- refund
- shutdown
- reassign

This is where the system moves beyond reporting into decision support.

### 18.5 Step 5: Approval Governance

If the issue meets policy conditions, it can be auto-approved. Otherwise, it stays in manual review.

Current demo policy:

- confidence >= 90% -> eligible for auto-approval
- confidence < 90% -> held for manual review

### 18.6 Step 6: Execution Simulation

For approved issues, the Execution Agent simulates the corrective step and updates:

- realized savings
- remaining risk
- issue status

### 18.7 Step 7: Audit Logging

The Audit Agent logs every major lifecycle event:

- detected
- analyzed
- recommended
- approved or rejected
- executed

This creates complete traceability for governance and review.

## 19. Professional Architecture Breakdown

From a technical perspective, AutoCFO can be described as five cooperating layers.

### 19.1 Experience Layer

Built with a static frontend:

- `frontend/index.html`
- `frontend/styles.css`
- `frontend/app.js`

Responsibilities:

- dashboard rendering
- user actions
- charts
- issue cards
- audit visualization
- upload interaction

### 19.2 API Layer

Built with FastAPI in:

- `app/main.py`

Responsibilities:

- HTTP endpoints
- static file serving
- upload handling
- preset access
- frontend/backend communication

### 19.3 Orchestration Layer

Main control flow lives in:

- `app/services/orchestrator.py`

Responsibilities:

- run analysis pipeline
- coordinate agents
- apply approval policy
- trigger execution
- update state

### 19.4 Intelligence Layer

Specialized service modules simulate enterprise agents:

- `detection_agent.py`
- `analysis_agent.py`
- `decision_agent.py`
- `execution_agent.py`
- `audit.py`

Responsibilities:

- finding issues
- explaining issues
- recommending actions
- simulating execution
- preserving traceability

### 19.5 State and Data Layer

Current demo runtime state is handled by:

- `app/store.py`
- `app/services/upload_parser.py`
- `app/services/scenario_loader.py`
- `data/mock_data.json`
- `sample_inputs/...`

Responsibilities:

- active dataset management
- mixed-file parsing
- preset loading
- issue storage
- summary calculation
- audit history storage

## 20. Textual Diagram References For Final Documentation

The following sections are written so they can be directly turned into diagrams later.

### 20.1 Architecture Diagram Content

Suggested diagram title:

- AutoCFO High-Level Architecture

Suggested blocks from left to right:

1. Data Sources
2. Data Intake and Parsing
3. AI Agent Layer
4. Decision and Approval Engine
5. Execution and Audit
6. Dashboard and Reporting

Suggested block details:

- Data Sources: CSV, PDF, Demo Presets, Mock Enterprise Data
- Data Intake and Parsing: upload parser, mixed dataset handler, normalization
- AI Agent Layer: data agent, detection agent, analysis agent, decision agent, execution agent, audit agent
- Decision and Approval Engine: confidence policy, manual approval, auto-approve remaining
- Execution and Audit: execution agent, audit agent, savings updates
- Dashboard and Reporting: executive briefing, issue queue, KPI cards, charts, audit trail

### 20.2 Workflow Diagram Content

Suggested diagram title:

- AutoCFO Decision Workflow

Suggested flow:

1. User uploads or loads preset
2. Data Agent normalizes dataset
3. Detection Agent finds issues
4. Analysis Agent explains cause
5. Decision Agent proposes action
6. Policy checks confidence threshold
7. Manual or automatic approval path
8. Execution Agent simulates action
9. Store updates savings and open risk
10. Audit Agent logs the full lifecycle
11. Dashboard refreshes asynchronously

### 20.3 Sequence Diagram Content

Suggested diagram title:

- AutoCFO Request Sequence

Suggested actors:

- User
- Frontend
- FastAPI Backend
- Orchestrator
- Agents
- Store

Suggested sequence:

1. User clicks Run AI Analysis
2. Frontend sends analysis request
3. Backend invokes orchestrator
4. Orchestrator calls Data Agent
5. Orchestrator calls Detection Agent
6. Orchestrator calls Analysis Agent
7. Orchestrator calls Decision Agent
8. Orchestrator stores issues and summary
9. Backend returns results
10. Frontend renders cards and charts
11. User approves action
12. Frontend sends approval request
13. Orchestrator triggers Execution Agent
14. Store recalculates totals
15. Audit entry is created
16. Frontend refreshes summaries asynchronously

### 20.4 Deployment Diagram Content

Suggested diagram title:

- AutoCFO Demo Deployment View

Suggested components:

- Browser UI
- Frontend static assets
- FastAPI backend
- sample files and mock data
- optional future database
- optional future enterprise connectors

Suggested note:

- Current demo uses in-memory state and local sample assets.
- Future version can attach PostgreSQL, cloud connectors, ERP integrations, and enterprise workflow APIs.

## 21. Suggested Image Prompts For External Diagram Generation

These prompts are written so you can paste them into another tool to create professional diagrams.

### 21.1 Prompt For High-Level Architecture

Create a clean enterprise SaaS architecture diagram for a product named AutoCFO. Use a modern white or dark-blue professional style with minimal colors, rounded rectangles, clean arrows, and boardroom presentation quality. Show six horizontal layers: Data Sources, Data Intake and Parsing, AI Agent Layer, Decision and Approval Engine, Execution and Audit, Dashboard and Reporting. Under Data Sources include CSV, PDF, Demo Presets, Mock Enterprise Data. Under AI Agent Layer include Data Agent, Detection Agent, Analysis Agent, Decision Agent, Execution Agent, Audit Agent. Under Dashboard and Reporting include Executive Briefing, Issue Queue, KPI Cards, Charts, Audit Trail. Add small captions showing that the system detects cost leakage, quantifies impact, recommends actions, executes approved workflows, and maintains governance.

### 21.2 Prompt For Workflow Diagram

Create a polished workflow diagram for AutoCFO showing the lifecycle from raw enterprise data to action. Use a left-to-right flow with clear icons and modern enterprise style. Steps should be: Upload or Load Preset, Normalize Data, Detect Issues, Explain Root Cause, Recommend Action, Apply Confidence Policy, Manual or Auto Approval, Execute Approved Action, Update Savings and Risk, Log Audit Trail, Refresh Dashboard. Keep typography highly readable for a hackathon presentation.

### 21.3 Prompt For Sequence Diagram

Create a professional sequence diagram for AutoCFO with actors User, Frontend, FastAPI Backend, Orchestrator, Agent Layer, and Store. Show the user running analysis, backend orchestrating agent calls, issues being saved, UI being refreshed, user approving an action, execution being simulated, store totals being recalculated, and audit logs being written. Use a clean enterprise presentation style suitable for documentation.

### 21.4 Prompt For Deployment Diagram

Create a deployment architecture diagram for AutoCFO. Show Browser UI connecting to a static frontend and a FastAPI backend. Show mock files and sample inputs feeding the backend. Add a dotted future-state section with PostgreSQL, ERP connectors, cloud billing connectors, helpdesk systems, Slack or Teams, and workflow automation APIs. Style it like a modern SaaS product architecture slide for investors or judges.

## 22. What Makes This Demo Unique

The strongest unique points of this demo are:

### 22.1 It Goes Beyond Dashboards

It does not stop at visualization.

It:

- detects
- explains
- decides
- executes
- audits

### 22.2 It Handles Mixed Enterprise Data

Many demos only support one file or one dataset type.

This one supports:

- multi-file inputs
- mixed records
- sectioned datasets
- preset datasets

### 22.3 It Uses Quantified Financial Math

The savings and leakage are not just labels.

They are tied to actual formulas.

### 22.4 It Works Inside Approval Governance

This is important for enterprise realism.

The system:

- does not blindly act on everything
- uses confidence rules
- keeps manual review paths
- logs what was auto-approved and what was held

### 22.5 It Is Demo-Friendly

The preset system, executive summary, charts, and styled UI make it very presentation-ready.

## 23. What This Demo Is Not Yet

Because this is still a demo round, some enterprise features are simulated rather than production-ready:

- no persistent database
- no authentication
- no real ERP or cloud integrations
- no real refund or shutdown actions
- no user role management
- no long-term historical storage

That is acceptable for the demo, because the goal is to prove the workflow, not yet build the full enterprise deployment.

## 24. What the Full Main Project Would Do Next

In the actual main project, the next stage would be to move from prototype intelligence to production-grade enterprise operations.

### 24.1 Real Data Integration

Integrate with:

- ERP systems
- procurement tools
- billing systems
- cloud usage systems
- helpdesk and SLA tools
- SaaS license systems

### 24.2 Persistent Storage

Add a database for:

- uploaded datasets
- detected issues
- approval history
- audit logs
- run history

### 24.3 More Leak Types

Add:

- overbilling vs rate cards
- unused subscriptions
- duplicate vendors
- budget variance
- invoice splitting
- team utilization waste

### 24.4 Enterprise Approval Routing

Support:

- finance approver chain
- infra approver chain
- delivery approver chain
- amount-based escalation
- dual approval rules

### 24.5 Real Workflow Actions

Instead of only simulation:

- create tickets
- send Slack or Teams alerts
- trigger workflow automations
- create finance tasks
- call downstream APIs

### 24.6 Historical Intelligence

Support:

- recurring leak detection
- trend analysis
- repeated vendor issues
- savings forecast
- monthly leakage patterns

### 24.7 Role-Based Views

Different views for:

- CFO
- finance operations
- delivery managers
- infrastructure teams

## 25. Suggested Demo Story

If presenting this live, the best story is:

1. Explain that enterprises do not just need dashboards, they need decision systems.
2. Show that AutoCFO ingests mixed enterprise data.
3. Run a preset or uploaded file.
4. Show the issues and quantified financial impact.
5. Point to the confidence-based auto-approval policy.
6. Approve one issue manually.
7. Run auto-approve remaining.
8. Show savings increase and risk decrease.
9. Open the audit trail and prove every step is tracked.
10. Close by explaining how this scales into the full enterprise project.

## 26. Suggested 3 To 4 Minute Video Structure

This section can help when recording the required demo video.

### 26.1 Opening: Problem and Vision

Say:

- enterprises do not just need dashboards
- they need systems that detect leakage and help take action
- AutoCFO is built to do exactly that

### 26.2 Show the Product Surface

Show:

- AutoCFO dashboard
- KPI cards
- executive briefing
- issue queue
- audit trail

### 26.3 Show Data Intake

Explain:

- the product accepts CSV, PDF, and mixed enterprise datasets
- demo presets exist for faster presentations

### 26.4 Run the Analysis

Narrate:

- the data is normalized
- AI agents detect issues
- impact is quantified
- actions are suggested

### 26.5 Show Governance

Highlight:

- confidence-based auto-approval
- manual approval for lower-confidence items
- asynchronous UI updates
- full audit logging

### 26.6 Show Outcome

Call out:

- savings realized
- risk reduced
- actions executed
- full traceability preserved

### 26.7 Close With Scale Vision

End with:

- this demo proves the workflow
- the full project will connect to real enterprise systems
- the same architecture can support broader FinOps and operational intelligence

## 27. Final One-Line Summary

AutoCFO is an AI-powered enterprise cost intelligence system that detects operational and financial leakage, quantifies impact, recommends actions, executes approved workflows, and keeps a complete audit trail in a demo-ready SaaS experience.
