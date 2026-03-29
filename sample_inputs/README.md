# Sample Inputs

This folder contains diversified CSV samples for website uploads.

What is included:
- Large and small transaction datasets
- Balanced and idle-heavy resource datasets
- Safe, urgent, and mixed SLA datasets
- Three ready-to-upload bundles: `bundle_alpha`, `bundle_beta`, and `bundle_gamma`
- Single-file mixed datasets: `mixed_records_master.csv` and `mixed_sections_master.csv`

Recommended demos:
- Upload `bundle_alpha/transactions.csv`, `bundle_alpha/resources.csv`, and `bundle_alpha/sla_tasks.csv` together for the original 48,000 savings flow.
- Upload `bundle_beta/transactions.csv`, `bundle_beta/resources.csv`, and `bundle_beta/sla_tasks.csv` together for a larger-risk scenario.
- Upload `bundle_gamma/transactions.csv`, `bundle_gamma/resources.csv`, and `bundle_gamma/sla_tasks.csv` together for a broader enterprise-style scenario.
- Upload `mixed_records_master.csv` for a single-file mixed upload using a `record_type` column.
- Upload `mixed_sections_master.csv` for a single-file mixed upload using `[transactions]`, `[resources]`, and `[sla_tasks]` sections.
- Upload any single CSV to test partial datasets.

PDF support is also enabled. PDF text may mix record types line by line, for example:
`vendor: ABC Ltd, invoice: INV001, amount: 25000, time: 10:00`
