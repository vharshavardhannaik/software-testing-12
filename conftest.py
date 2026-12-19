"""
Pytest Configuration, Fixtures, and HTML Reporting Hooks.

Provides:
- Session configuration loaded from config/config.json
- WebDriver fixtures (function-scoped and class-scoped) with automatic quit()
- Automatic screenshot capture on test failure
- Custom pytest-html report columns (Test Case ID, Description, Expected, Actual)
"""

from __future__ import annotations

import base64
import html
from datetime import datetime
from pathlib import Path
from typing import Any, Generator

import pytest

from utilities.data_reader import get_project_root, load_config
from utilities.driver_factory import create_driver
from utilities.screenshot import capture_screenshot


def pytest_configure(config: pytest.Config) -> None:
    """Ensure output directories exist and register custom test case metadata markers."""
    root = get_project_root()
    cfg = load_config()

    reports_dir = root / cfg.get("paths", {}).get("reports_dir", "reports")
    screenshots_dir = root / cfg.get("paths", {}).get("screenshots_dir", "screenshots")
    reports_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    config.addinivalue_line(
        "markers",
        "tc_meta(tc_id, description, expected): Attach test case metadata for HTML reports",
    )

    # Populate pytest-metadata environment table when plugin is active
    try:
        from pytest_metadata.plugin import metadata_key

        if metadata_key in config.stash:
            config.stash[metadata_key]["Project Name"] = cfg.get(
                "project_name", "Ixigo Flight Search Automation"
            )
            config.stash[metadata_key]["Target URL"] = cfg.get("base_url", "")
            config.stash[metadata_key]["Browser"] = cfg.get("browser", "chrome")
            config.stash[metadata_key]["Execution Time"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
    except Exception:
        pass


def pytest_html_report_title(report: Any) -> None:
    """Set the HTML report title from config.json."""
    cfg = load_config()
    report.title = cfg.get("project_name", "Ixigo Flight Search Automation")


def pytest_html_results_table_header(cells: list[str]) -> None:
    """Add custom college assignment columns to the pytest-html results table."""
    cells.insert(1, "<th>Test Case ID</th>")
    cells.insert(2, "<th>Description</th>")
    cells.insert(3, "<th>Expected Result</th>")
    cells.insert(4, "<th>Actual Result</th>")


def pytest_html_results_table_row(report: Any, cells: list[str]) -> None:
    """Populate custom columns for each test row in the pytest-html report."""
    tc_id = html.escape(getattr(report, "tc_id", "-"))
    tc_desc = html.escape(getattr(report, "tc_desc", "-"))
    tc_expected = html.escape(getattr(report, "tc_expected", "-"))
    tc_actual = html.escape(getattr(report, "tc_actual", "-"))

    cells.insert(1, f"<td>{tc_id}</td>")
    cells.insert(2, f"<td>{tc_desc}</td>")
    cells.insert(3, f"<td>{tc_expected}</td>")
    cells.insert(4, f"<td>{tc_actual}</td>")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Generator[None, Any, None]:
    """
    Hook executed after each test phase.
    - Populates Test Case ID, Description, Expected, and Actual result on the report.
    - Captures and embeds a screenshot automatically whenever a test fails.
    """
    outcome = yield
    report = outcome.get_result()

    marker = item.get_closest_marker("tc_meta")
    tc_id = marker.kwargs.get("tc_id", item.name) if marker else item.name
    tc_desc = marker.kwargs.get("description", (item.obj.__doc__ or "").strip()) if marker else ""
    tc_expected = marker.kwargs.get("expected", "Test passes without errors") if marker else ""

    report.tc_id = str(tc_id)
    report.tc_desc = str(tc_desc)
    report.tc_expected = str(tc_expected)

    custom_actual = getattr(item, "tc_actual", None)
    if custom_actual:
        report.tc_actual = str(custom_actual)
    elif report.passed:
        report.tc_actual = "Executed as expected (PASS)"
    elif report.failed:
        longrepr_str = str(report.longreprtext).splitlines()[-1] if report.longreprtext else "Assertion/Execution failed"
        report.tc_actual = f"FAILED: {longrepr_str[:180]}"
    else:
        report.tc_actual = report.outcome.upper()

    # Attach screenshot on test failure or setup error (or explicit screenshot attached by test)
    if call.when in ("setup", "call"):
        extras_list = getattr(report, "extras", [])
        try:
            import pytest_html.extras as html_extras
        except ImportError:
            html_extras = None

        attached_shot: Path | None = getattr(item, "tc_screenshot_path", None)
        if report.failed and attached_shot is None:
            active_driver = item.funcargs.get("driver") or item.funcargs.get("class_driver")
            if active_driver is not None:
                try:
                    attached_shot = capture_screenshot(active_driver, f"FAIL_{tc_id}")
                except Exception:
                    attached_shot = None

        if attached_shot is not None and Path(attached_shot).exists() and html_extras is not None:
            encoded = base64.b64encode(Path(attached_shot).read_bytes()).decode("ascii")
            extras_list.append(html_extras.png(encoded, name=Path(attached_shot).name))
            report.extras = extras_list


@pytest.fixture(scope="session")
def app_config() -> dict[str, Any]:
    """Provide loaded config.json dictionary to all tests."""
    return load_config()


@pytest.fixture(scope="function")
def driver(app_config: dict[str, Any]) -> Generator[Any, None, None]:
    """Function-scoped Chrome WebDriver session with guaranteed cleanup."""
    web_driver = create_driver(app_config)
    yield web_driver
    web_driver.quit()


@pytest.fixture(scope="class")
def class_driver(app_config: dict[str, Any]) -> Generator[Any, None, None]:
    """Class-scoped Chrome WebDriver session for multi-step sequential test flows."""
    web_driver = create_driver(app_config)
    yield web_driver
    web_driver.quit()
