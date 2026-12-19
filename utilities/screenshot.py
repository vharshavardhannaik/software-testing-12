"""
Screenshot Capture Utility.

Saves timestamped PNG screenshots into the configured screenshots/ directory
for both test execution evidence (TC14) and automatic failure diagnostics.
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from selenium.webdriver.remote.webdriver import WebDriver

from utilities.data_reader import get_project_root, load_config


def _sanitize_filename(name: str) -> str:
    """Replace characters unsafe for Windows filenames with underscores."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


def capture_screenshot(
    driver: WebDriver,
    name_prefix: str,
    screenshots_dir: str | Path | None = None,
) -> Path:
    """
    Capture a screenshot from the active WebDriver session.

    Args:
        driver: Active Selenium WebDriver instance.
        name_prefix: Descriptive label (e.g., test case ID or failure name).
        screenshots_dir: Target folder; defaults to config paths.screenshots_dir.

    Returns:
        Path to the saved PNG screenshot file.
    """
    root = get_project_root()
    if screenshots_dir is None:
        config = load_config()
        screenshots_dir = config.get("paths", {}).get("screenshots_dir", "screenshots")

    target_dir = Path(screenshots_dir)
    if not target_dir.is_absolute():
        target_dir = root / target_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_prefix = _sanitize_filename(name_prefix) or "screenshot"
    file_path = target_dir / f"{safe_prefix}_{timestamp}.png"

    driver.save_screenshot(str(file_path))
    return file_path
