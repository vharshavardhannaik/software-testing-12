"""
Negative & Input Validation Test Suite (TC13).

Reads invalid/edge-case test rows from test_data/test_data.csv and verifies
that Ixigo or the page object validation handles same-city, missing,
and non-existent city inputs safely without navigating to invalid results.
"""

from __future__ import annotations

from typing import Any

import pytest
from selenium.common.exceptions import NoSuchElementException, TimeoutException

from pages.home_page import HomePage
from utilities.data_reader import read_test_data
from utilities.screenshot import capture_screenshot

INVALID_SEARCH_CASES = read_test_data(only_valid=False)


@pytest.mark.validation
@pytest.mark.tc_meta(
    tc_id="TC13",
    description="Verify that invalid or missing input is handled appropriately.",
    expected="System displays validation error or prevents invalid flight search navigation.",
)
@pytest.mark.parametrize(
    "test_row",
    INVALID_SEARCH_CASES,
    ids=[row["test_case_id"] for row in INVALID_SEARCH_CASES],
)
def test_tc13_invalid_or_missing_input_handling(
    request: pytest.FixtureRequest,
    driver: Any,
    app_config: dict[str, Any],
    test_row: dict[str, str],
) -> None:
    """TC13: Verify invalid or missing flight search inputs from test_data.csv."""
    tc_id = test_row["test_case_id"]
    expected = test_row["expected_result"].upper()

    timeouts = app_config.get("timeouts", {})
    home = HomePage(
        driver,
        timeout=int(timeouts.get("explicit_wait", 20)),
        short_wait=int(timeouts.get("short_wait", 5)),
    )
    home.open(app_config["base_url"])
    if home.is_blocked_or_error_page():
        pytest.fail(f"Ixigo blocked or failed to load: title='{driver.title}'")

    home.close_initial_popups()

    if expected == "ERROR_MISSING_INPUT":
        home.enter_source_city(test_row["source_city"])
        with pytest.raises(ValueError):
            home.enter_destination_city(test_row["destination_city"])
        shot = capture_screenshot(driver, f"TC13_{tc_id}")
        request.node.tc_screenshot_path = shot
        request.node.tc_actual = f"[{tc_id}] Missing destination input rejected cleanly."
        return

    if expected == "ERROR_INVALID_CITY":
        with pytest.raises((NoSuchElementException, TimeoutException)):
            home.enter_source_city(test_row["source_city"])
        shot = capture_screenshot(driver, f"TC13_{tc_id}")
        request.node.tc_screenshot_path = shot
        request.node.tc_actual = (
            f"[{tc_id}] Invalid city '{test_row['source_city']}' produced no valid airport match."
        )
        return

    if expected == "ERROR_SAME_CITY":
        home.enter_source_city(test_row["source_city"])
        home.enter_destination_city(test_row["destination_city"])
        home.click_search()

        err_msg = home.get_validation_error_text()
        stayed_on_home = "search/result/flight" not in driver.current_url.lower()
        shot = capture_screenshot(driver, f"TC13_{tc_id}")
        request.node.tc_screenshot_path = shot

        assert stayed_on_home or bool(err_msg), (
            f"[{tc_id}] Expected validation block for identical From/To cities."
        )
        request.node.tc_actual = (
            f"[{tc_id}] Same-city search prevented (error='{err_msg or 'remained on search widget'}')."
        )
        return

    pytest.fail(f"Unsupported expected_result token in CSV: {expected}")
