"""
External Configuration and Test Data Reader Utility.

Reads configuration settings from config/config.json and test case inputs
from test_data/test_data.csv using pandas so that no test data is hardcoded
inside Python test scripts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def get_project_root() -> Path:
    """Return the root directory of the Ixigo automation project."""
    return Path(__file__).resolve().parent.parent


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load JSON configuration from config/config.json."""
    root = get_project_root()
    resolved_path = Path(config_path) if config_path else root / "config" / "config.json"
    if not resolved_path.is_absolute():
        resolved_path = root / resolved_path

    with resolved_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def read_test_data(
    csv_path: str | Path | None = None,
    only_valid: bool | None = None,
) -> list[dict[str, str]]:
    """
    Read external test data rows from test_data.csv using pandas.

    Args:
        csv_path: Optional path to the CSV file. Defaults to config paths.test_data_csv.
        only_valid:
            - True: return rows where expected_result == 'PASS'
            - False: return rows where expected_result != 'PASS'
            - None: return all rows

    Returns:
        List of dictionaries representing each CSV row with string values.
    """
    root = get_project_root()
    if csv_path is None:
        config = load_config()
        csv_path = config.get("paths", {}).get("test_data_csv", "test_data/test_data.csv")

    resolved_path = Path(csv_path)
    if not resolved_path.is_absolute():
        resolved_path = root / resolved_path

    # Keep empty cells as empty strings rather than NaN for clean Selenium input handling
    dataframe = pd.read_csv(resolved_path, dtype=str, keep_default_na=False)
    records: list[dict[str, str]] = [
        {str(key): str(val).strip() for key, val in row.items()}
        for row in dataframe.to_dict(orient="records")
    ]

    if only_valid is True:
        return [row for row in records if row.get("expected_result", "").upper() == "PASS"]
    if only_valid is False:
        return [row for row in records if row.get("expected_result", "").upper() != "PASS"]
    return records
