from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi import HTTPException

from app.models import DatasetPayload
from app.services.upload_parser import DATASET_TYPES, parse_csv_content


@dataclass(frozen=True)
class ScenarioDefinition:
    id: str
    label: str
    description: str
    files: tuple[str, ...]


SCENARIOS: tuple[ScenarioDefinition, ...] = (
    ScenarioDefinition(
        id="default",
        label="Default Demo",
        description="Original built-in demo dataset with one issue per core category.",
        files=(),
    ),
    ScenarioDefinition(
        id="bundle-alpha",
        label="Alpha Recovery",
        description="Classic 48K savings flow across duplicates, idle resources, and SLA prevention.",
        files=(
            "bundle_alpha/transactions.csv",
            "bundle_alpha/resources.csv",
            "bundle_alpha/sla_tasks.csv",
        ),
    ),
    ScenarioDefinition(
        id="bundle-beta",
        label="Beta Risk Spike",
        description="Larger procurement and operations leakage for a stronger financial impact demo.",
        files=(
            "bundle_beta/transactions.csv",
            "bundle_beta/resources.csv",
            "bundle_beta/sla_tasks.csv",
        ),
    ),
    ScenarioDefinition(
        id="bundle-gamma",
        label="Gamma Enterprise",
        description="Broader enterprise-style scenario with more records, more waste, and more SLA pressure.",
        files=(
            "bundle_gamma/transactions.csv",
            "bundle_gamma/resources.csv",
            "bundle_gamma/sla_tasks.csv",
        ),
    ),
    ScenarioDefinition(
        id="mixed-records",
        label="Mixed Master Records",
        description="Single mixed file using a record_type column for one-file demos.",
        files=("mixed_records_master.csv",),
    ),
    ScenarioDefinition(
        id="mixed-sections",
        label="Mixed Master Sections",
        description="Single mixed file using transactions, resources, and SLA sections.",
        files=("mixed_sections_master.csv",),
    ),
)


def list_scenarios() -> list[dict[str, str]]:
    return [
        {
            "id": scenario.id,
            "label": scenario.label,
            "description": scenario.description,
        }
        for scenario in SCENARIOS
    ]


def load_scenario_dataset(samples_dir: Path, scenario_id: str, default_dataset: DatasetPayload) -> tuple[DatasetPayload, str]:
    scenario = next((item for item in SCENARIOS if item.id == scenario_id), None)
    if scenario is None:
        raise HTTPException(status_code=404, detail="Scenario not found")

    if scenario.id == "default":
        return default_dataset.model_copy(deep=True), "Built-in mock dataset"

    aggregate = {dataset_type: [] for dataset_type in DATASET_TYPES}
    loaded_files: list[str] = []

    for relative_path in scenario.files:
        file_path = (samples_dir / relative_path).resolve()
        if not file_path.is_file():
            raise HTTPException(status_code=404, detail=f"Scenario file missing: {relative_path}")
        parsed = parse_csv_content(file_path.read_text(encoding="utf-8-sig"), file_path.name)
        for dataset_type in DATASET_TYPES:
            aggregate[dataset_type].extend(parsed[dataset_type])
        loaded_files.append(relative_path)

    return DatasetPayload(**aggregate), f"Scenario: {scenario.label} ({', '.join(loaded_files)})"
