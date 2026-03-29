# AutoCFO Prototype

AutoCFO is a working prototype for AI-driven cost intelligence and approval-based autonomous action.

## Stack

- Backend: FastAPI
- Frontend: HTML, CSS, vanilla JavaScript
- File intake: CSV and PDF upload from the web dashboard

## Run

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the app:

```powershell
uvicorn app.main:app --reload
```

4. Open:

```text
http://127.0.0.1:8000
```

## Upload workflow

1. Click `Load Default Dataset` if you want the built-in demo.
2. Or upload one or more `.csv` / `.pdf` files using the `Dataset Intake` panel.
3. Click `Run AI Analysis`.
4. Review issues, reasons, and financial impact.
5. Approve or reject actions, or enable `Auto Mode` before analysis.
6. Review the live audit trail and savings summary.

## CSV expectations

Supported dataset families:

- Transactions: `id,vendor,invoice,amount,time`
- Resources: `name,cost,utilization`
- SLA tasks: `task,deadline_hours,progress,penalty`

Upload formats supported:

- Single-family CSV inferred from headers or filename
- Mixed CSV with a `record_type` column
- Mixed sectioned CSV with blocks like `[transactions]`, `[resources]`, and `[sla_tasks]`

Example mixed CSV using `record_type`:

```text
record_type,id,vendor,invoice,amount,time,name,cost,utilization,task,deadline_hours,progress,penalty
transactions,1,ABC Ltd,INV001,25000,10:00,,,,,,,
resources,,,,,,Server A,10000,0.2,,,,
sla_tasks,,,,,,,,,Delivery A,2,60,20000
```

Example sectioned CSV:

```text
[transactions]
id,vendor,invoice,amount,time
1,ABC Ltd,INV001,25000,10:00

[resources]
name,cost,utilization
Server A,10000,0.2

[sla_tasks]
task,deadline_hours,progress,penalty
Delivery A,2,60,20000
```

## PDF expectations

PDF text may contain mixed line-style records, for example:

```text
vendor: ABC Ltd, invoice: INV001, amount: 25000, time: 10:00
name: Server A, cost: 10000, utilization: 0.2
task: Delivery A, deadline_hours: 2, progress: 60, penalty: 20000
```

## Sample inputs

Sample CSV files live in `sample_inputs/`.

Recommended demos:

- `sample_inputs/bundle_alpha/` for the original 48,000 savings flow
- `sample_inputs/bundle_beta/` for a larger-risk scenario
- `sample_inputs/bundle_gamma/` for a broader enterprise-style scenario
- `sample_inputs/mixed_records_master.csv` for a single-file mixed upload using `record_type`
- `sample_inputs/mixed_sections_master.csv` for a single-file mixed upload using sections
