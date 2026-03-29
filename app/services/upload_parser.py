from __future__ import annotations

import csv
import io
import re
from pathlib import Path
from typing import Callable

from fastapi import HTTPException, UploadFile

from app.models import DatasetPayload

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None


DATASET_TYPES = ("transactions", "resources", "sla_tasks")
NORMALIZED_FIELD_MAP = {
    "invoiceid": "invoice",
    "invoice_no": "invoice",
    "invoice_number": "invoice",
    "server": "name",
    "resource": "name",
    "hostname": "name",
    "deadline": "deadline_hours",
    "deadlinehrs": "deadline_hours",
    "deadlinehours": "deadline_hours",
    "utilisation": "utilization",
    "type": "record_type",
    "recordtype": "record_type",
    "dataset": "record_type",
    "section": "record_type",
}


def normalize_header(value: str) -> str:
    compact = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    return NORMALIZED_FIELD_MAP.get(compact.replace("_", ""), compact)


def empty_aggregate() -> dict[str, list[dict[str, object]]]:
    return {dataset_type: [] for dataset_type in DATASET_TYPES}


def to_float(value: str, default: float = 0.0) -> float:
    cleaned = str(value).strip().replace(",", "")
    cleaned = cleaned.replace("?", "").replace("rs.", "").replace("rs", "")
    return float(cleaned or default)


def to_int(value: str, default: int = 0) -> int:
    return int(round(to_float(value, default)))


def infer_dataset_type(filename: str, headers: set[str]) -> str | None:
    lower_name = filename.lower()
    if {"vendor", "invoice", "amount"}.issubset(headers) or "transaction" in lower_name:
        return "transactions"
    if {"name", "cost", "utilization"}.issubset(headers) or "resource" in lower_name:
        return "resources"
    if {"task", "deadline_hours", "progress", "penalty"}.issubset(headers) or "sla" in lower_name:
        return "sla_tasks"
    return None


def normalize_record_type(value: str) -> str | None:
    normalized = normalize_header(value)
    aliases = {
        "transaction": "transactions",
        "transactions": "transactions",
        "payment": "transactions",
        "payments": "transactions",
        "resource": "resources",
        "resources": "resources",
        "infra": "resources",
        "infrastructure": "resources",
        "sla": "sla_tasks",
        "sla_task": "sla_tasks",
        "sla_tasks": "sla_tasks",
        "task": "sla_tasks",
        "tasks": "sla_tasks",
    }
    return aliases.get(normalized)


def parse_transactions(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    parsed: list[dict[str, object]] = []
    for idx, row in enumerate(rows, start=1):
        parsed.append(
            {
                "id": to_int(row.get("id", idx), idx),
                "vendor": row.get("vendor", "Unknown Vendor").strip(),
                "invoice": row.get("invoice", f"INV{idx:03d}").strip(),
                "amount": to_float(row.get("amount", 0)),
                "time": row.get("time", row.get("timestamp", "09:00")).strip(),
            }
        )
    return parsed


def parse_resources(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    parsed: list[dict[str, object]] = []
    for row in rows:
        utilization_raw = str(row.get("utilization", "0")).strip()
        utilization = to_float(utilization_raw.rstrip("%"))
        if utilization > 1:
            utilization = utilization / 100
        parsed.append(
            {
                "name": row.get("name", "Unnamed Resource").strip(),
                "cost": to_float(row.get("cost", 0)),
                "utilization": round(utilization, 2),
            }
        )
    return parsed


def parse_sla_tasks(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    parsed: list[dict[str, object]] = []
    for row in rows:
        parsed.append(
            {
                "task": row.get("task", "Unnamed Task").strip(),
                "deadline_hours": to_int(row.get("deadline_hours", 0)),
                "progress": to_int(row.get("progress", 0)),
                "penalty": to_float(row.get("penalty", 0)),
            }
        )
    return parsed


PARSERS: dict[str, Callable[[list[dict[str, str]]], list[dict[str, object]]]] = {
    "transactions": parse_transactions,
    "resources": parse_resources,
    "sla_tasks": parse_sla_tasks,
}


def apply_parser(dataset_type: str, rows: list[dict[str, str]]) -> list[dict[str, object]]:
    cleaned_rows = []
    for row in rows:
        cleaned = {key: value for key, value in row.items() if key != "record_type"}
        if any(str(value).strip() for value in cleaned.values()):
            cleaned_rows.append(cleaned)
    return PARSERS[dataset_type](cleaned_rows)


def aggregate_by_record_type(rows: list[dict[str, str]]) -> dict[str, list[dict[str, object]]]:
    grouped: dict[str, list[dict[str, str]]] = {dataset_type: [] for dataset_type in DATASET_TYPES}
    for row in rows:
        record_type = normalize_record_type(row.get("record_type", ""))
        if not record_type:
            continue
        grouped[record_type].append(row)

    aggregate = empty_aggregate()
    for dataset_type, dataset_rows in grouped.items():
        if dataset_rows:
            aggregate[dataset_type].extend(apply_parser(dataset_type, dataset_rows))
    return aggregate


def parse_sectioned_csv(content: str, filename: str) -> dict[str, list[dict[str, object]]]:
    aggregate = empty_aggregate()
    current_type: str | None = None
    current_headers: list[str] | None = None
    current_rows: list[dict[str, str]] = []

    def flush_section() -> None:
        nonlocal current_headers, current_rows, current_type
        if current_type and current_rows:
            aggregate[current_type].extend(apply_parser(current_type, current_rows))
        current_headers = None
        current_rows = []

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            flush_section()
            current_type = normalize_record_type(line[1:-1])
            if not current_type:
                raise HTTPException(status_code=400, detail=f"Unknown section {line} in {filename}.")
            continue
        if current_type is None:
            raise HTTPException(
                status_code=400,
                detail=f"{filename} looks like a sectioned file but is missing a valid section header.",
            )
        if current_headers is None:
            current_headers = [normalize_header(part) for part in next(csv.reader([line]))]
            continue
        values = next(csv.reader([line]))
        padded_values = values + [""] * max(0, len(current_headers) - len(values))
        row = {header: padded_values[idx] if idx < len(padded_values) else "" for idx, header in enumerate(current_headers)}
        current_rows.append(row)

    flush_section()
    if not any(aggregate.values()):
        raise HTTPException(status_code=400, detail=f"No supported records found in {filename}.")
    return aggregate


def parse_single_table_csv(content: str, filename: str) -> dict[str, list[dict[str, object]]]:
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail=f"{filename} is empty or missing headers.")

    normalized_rows = [
        {normalize_header(key): (value or "") for key, value in row.items() if key}
        for row in reader
    ]
    normalized_headers = {normalize_header(name) for name in reader.fieldnames if name}

    if "record_type" in normalized_headers:
        aggregate = aggregate_by_record_type(normalized_rows)
        if any(aggregate.values()):
            return aggregate

    dataset_type = infer_dataset_type(filename, set(normalized_rows[0].keys()) if normalized_rows else normalized_headers)
    if not dataset_type:
        raise HTTPException(status_code=400, detail=f"Could not infer dataset type for {filename}.")

    aggregate = empty_aggregate()
    aggregate[dataset_type].extend(apply_parser(dataset_type, normalized_rows))
    return aggregate


def parse_csv_content(content: str, filename: str) -> dict[str, list[dict[str, object]]]:
    stripped = content.lstrip()
    if stripped.startswith("["):
        return parse_sectioned_csv(content, filename)
    return parse_single_table_csv(content, filename)


def parse_pdf_content(file_bytes: bytes, filename: str) -> dict[str, list[dict[str, object]]]:
    if PdfReader is None:
        raise HTTPException(status_code=500, detail="PDF support is unavailable until pypdf is installed.")

    reader = PdfReader(io.BytesIO(file_bytes))
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    if not extracted.strip():
        raise HTTPException(status_code=400, detail=f"{filename} did not contain extractable text.")

    grouped: dict[str, list[dict[str, str]]] = {dataset_type: [] for dataset_type in DATASET_TYPES}
    lines = [line.strip() for line in extracted.splitlines() if line.strip()]
    for line in lines:
        parts = [part.strip() for part in line.split(",") if part.strip()]
        row: dict[str, str] = {}
        for part in parts:
            if ":" in part:
                key, value = part.split(":", 1)
                row[normalize_header(key)] = value.strip()
        if not row:
            continue
        explicit_type = normalize_record_type(row.get("record_type", ""))
        dataset_type = explicit_type or infer_dataset_type("pdf", set(row.keys()))
        if dataset_type:
            grouped[dataset_type].append(row)

    if not any(grouped.values()):
        raise HTTPException(
            status_code=400,
            detail="PDF parsing expects line records like 'vendor: ABC, invoice: INV001, amount: 25000'.",
        )

    aggregate = empty_aggregate()
    for dataset_type, rows in grouped.items():
        if rows:
            aggregate[dataset_type].extend(apply_parser(dataset_type, rows))
    return aggregate


async def build_dataset_from_uploads(files: list[UploadFile]) -> tuple[DatasetPayload, str]:
    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one CSV or PDF file.")

    aggregated = empty_aggregate()
    source_names: list[str] = []

    for file in files:
        suffix = Path(file.filename or "upload").suffix.lower()
        content = await file.read()
        if suffix == ".csv":
            parsed = parse_csv_content(content.decode("utf-8-sig"), file.filename or "upload.csv")
        elif suffix == ".pdf":
            parsed = parse_pdf_content(content, file.filename or "upload.pdf")
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.filename}")

        for dataset_type in DATASET_TYPES:
            aggregated[dataset_type].extend(parsed[dataset_type])
        source_names.append(file.filename or "upload")

    dataset = DatasetPayload(**aggregated)
    source = f"Uploaded files: {', '.join(source_names)}"
    return dataset, source
