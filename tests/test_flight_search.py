"""
Flight Search End-to-End Test Suite (TC06 - TC12, TC14).

Reads all test inputs (cities, dates, traveller counts, expected outcomes)
from test_data/test_data.csv without hardcoding test inputs in Python.
Only performs non-destructive flight search (never bookings or payments).
"""

from __future__ import annotations

from typing import Any

import pytest

from pages.flight_page import FlightResultsPage
from pages.home_page import HomePage
from utilities.data_reader import read_test_data
from utilities.screenshot import capture_screenshot

VALID_SEARCH_CASES = read_test_data(only_valid=True)
PRIMARY_CASE = VALID_SEARCH_CASES[0]


@pytest.mark.flight_search
class TestFlightSearchFlow:
    """
    Stepwise flight search verification (TC06 - TC12 & TC14) using the first
    valid row from test_data.csv so each assignment test case ID is individually
    tracked and reported.
    """

    state: dict[str, Any] = {}

    @pytest.fixture(scope="class", autouse=True)
    @classmethod
    def open_clean_homepage(cls, class_driver: Any, app_config: dict[str, Any]) -> HomePage:
        """Open Ixigo and close initial popups once for the sequential flow."""
        timeouts = app_config.get("timeouts", {})
        page = HomePage(
            class_driver,
            timeout=int(timeouts.get("explicit_wait", 20)),
            short_wait=int(timeouts.get("short_wait", 5)),
        )
        page.open(app_config["base_url"])
        if not page.is_blocked_or_error_page():
            page.close_initial_popups()
        return page

    @staticmethod
    def _ensure_loaded(page: HomePage, request: pytest.FixtureRequest) -> None:
        """Fail fast with a descriptive message if Ixigo returned a block/error page."""
        if page.is_blocked_or_error_page():
            request.node.tc_actual = (
                f"Ixigo blocked or failed to load (title='{page.get_title()}')."
            )
            pytest.fail(request.node.tc_actual)

    @pytest.mark.tc_meta(
        tc_id="TC06",
        description="Enter the source and destination cities using values from test_data.csv.",
        expected="From and To cities are selected from autocomplete using CSV values.",
    )
    def test_tc06_enter_source_and_destination_from_csv(
        self,
        request: pytest.FixtureRequest,
        open_clean_homepage: HomePage,
    ) -> None:
        """TC06: Enter source and destination cities from test_data.csv."""
        self._ensure_loaded(open_clean_homepage, request)
        has_return = bool(PRIMARY_CASE["return_date"].strip())
        open_clean_homepage.select_trip_type(round_trip=has_return)

        src_code = open_clean_homepage.enter_source_city(PRIMARY_CASE["source_city"])
        dst_code = open_clean_homepage.enter_destination_city(PRIMARY_CASE["destination_city"])

        self.__class__.state["source_code"] = src_code
        self.__class__.state["destination_code"] = dst_code

        from_val = open_clean_homepage.get_selected_from_value()
        to_val = open_clean_homepage.get_selected_to_value()
        assert PRIMARY_CASE["source_city"].lower() in from_val.lower() or src_code in from_val
        assert PRIMARY_CASE["destination_city"].lower() in to_val.lower() or dst_code in to_val
        request.node.tc_actual = (
            f"Entered From='{PRIMARY_CASE['source_city']}' ({src_code}), "
            f"To='{PRIMARY_CASE['destination_city']}' ({dst_code})."
        )

    @pytest.mark.tc_meta(
        tc_id="TC07",
        description="Select the departure date using external test data.",
        expected="Departure date from test_data.csv is selected on the calendar.",
    )
    def test_tc07_select_departure_date(
        self,
        request: pytest.FixtureRequest,
        open_clean_homepage: HomePage,
    ) -> None:
        """TC07: Select departure date from external CSV data."""
        self._ensure_loaded(open_clean_homepage, request)
        open_clean_homepage.select_departure_date(PRIMARY_CASE["departure_date"])
        request.node.tc_actual = f"Selected departure date '{PRIMARY_CASE['departure_date']}'."

    @pytest.mark.tc_meta(
        tc_id="TC08",
        description="Select the return date if required.",
        expected="Return date is selected when present in test_data.csv, or skipped for one-way search.",
    )
    def test_tc08_select_return_date_if_required(
        self,
        request: pytest.FixtureRequest,
        open_clean_homepage: HomePage,
    ) -> None:
        """TC08: Conditionally select return date if provided in CSV."""
        self._ensure_loaded(open_clean_homepage, request)
        ret_date = PRIMARY_CASE["return_date"].strip()
        if ret_date:
            open_clean_homepage.select_return_date(ret_date)
            request.node.tc_actual = f"Selected return date '{ret_date}'."
        else:
            request.node.tc_actual = "One-way search in primary CSV row; return date not required."

    @pytest.mark.tc_meta(
        tc_id="TC09",
        description="Select the number of travellers.",
        expected="Traveller count from test_data.csv is applied.",
    )
    def test_tc09_select_travellers(
        self,
        request: pytest.FixtureRequest,
        open_clean_homepage: HomePage,
    ) -> None:
        """TC09: Select adult traveller count from test_data.csv."""
        self._ensure_loaded(open_clean_homepage, request)
        count = int(PRIMARY_CASE["traveller_count"])
        open_clean_homepage.select_travellers(count)
        request.node.tc_actual = f"Applied {count} adult traveller(s) from CSV."

    @pytest.mark.tc_meta(
        tc_id="TC10",
        description="Click the Search button.",
        expected="Clicking Search submits the query and navigates to flight search URL.",
    )
    def test_tc10_click_search_button(
        self,
        request: pytest.FixtureRequest,
        class_driver: Any,
        open_clean_homepage: HomePage,
    ) -> None:
        """TC10: Click the Search button."""
        self._ensure_loaded(open_clean_homepage, request)
        open_clean_homepage.click_search()
        request.node.tc_actual = f"Clicked Search; current URL is {class_driver.current_url}."

    @pytest.mark.tc_meta(
        tc_id="TC11",
        description="Verify that flight search results are displayed.",
        expected="At least one flight listing card is displayed on the results page.",
    )
    def test_tc11_verify_flight_results_displayed(
        self,
        request: pytest.FixtureRequest,
        class_driver: Any,
        app_config: dict[str, Any],
        open_clean_homepage: HomePage,
    ) -> None:
        """TC11: Verify flight search results load on FlightResultsPage."""
        self._ensure_loaded(open_clean_homepage, request)
        results_page = FlightResultsPage(
            class_driver,
            timeout=int(app_config.get("timeouts", {}).get("explicit_wait", 20)) + 10,
        )
        loaded = results_page.wait_for_results_to_load()
        flight_count = results_page.get_flight_count()
        assert loaded and flight_count > 0, (
            f"Flight search results did not load. URL={class_driver.current_url}"
        )
        request.node.tc_actual = f"Displayed {flight_count} flight listing card(s)."

    @pytest.mark.tc_meta(
        tc_id="TC12",
        description="Verify that the source and destination shown in search results match the input data.",
        expected="Results page displays matching source and destination cities/airport codes.",
    )
    def test_tc12_verify_source_and_destination_match_results(
        self,
        request: pytest.FixtureRequest,
        class_driver: Any,
        app_config: dict[str, Any],
        open_clean_homepage: HomePage,
    ) -> None:
        """TC12: Verify source and destination on results page match CSV input."""
        self._ensure_loaded(open_clean_homepage, request)
        results_page = FlightResultsPage(
            class_driver,
            timeout=int(app_config.get("timeouts", {}).get("explicit_wait", 20)),
        )
        matched, summary = results_page.verify_route_matches(
            source_city=PRIMARY_CASE["source_city"],
            destination_city=PRIMARY_CASE["destination_city"],
            source_code=self.__class__.state.get("source_code", ""),
            destination_code=self.__class__.state.get("destination_code", ""),
        )
        assert matched, f"Route mismatch in results: {summary}"
        request.node.tc_actual = f"Route verified in results ({summary})."

    @pytest.mark.tc_meta(
        tc_id="TC14",
        description="Capture screenshots of test execution.",
        expected="PNG screenshot file is captured and saved in screenshots/ directory.",
    )
    def test_tc14_capture_execution_screenshot(
        self,
        request: pytest.FixtureRequest,
        class_driver: Any,
    ) -> None:
        """TC14: Capture and verify execution screenshot saved to screenshots/."""
        screenshot_path = capture_screenshot(class_driver, "TC14_flight_search_execution")
        assert screenshot_path.exists() and screenshot_path.stat().st_size > 0
        request.node.tc_screenshot_path = screenshot_path
        request.node.tc_actual = f"Captured screenshot at {screenshot_path.name}."


@pytest.mark.flight_search
@pytest.mark.tc_meta(
    tc_id="TC06-TC12 (CSV)",
    description="End-to-end CSV-driven flight search across all valid rows in test_data.csv.",
    expected="All valid CSV flight search rows return matching flight search results.",
)
@pytest.mark.parametrize(
    "test_row",
    VALID_SEARCH_CASES,
    ids=[row["test_case_id"] for row in VALID_SEARCH_CASES],
)
def test_csv_driven_flight_search_end_to_end(
    request: pytest.FixtureRequest,
    driver: Any,
    app_config: dict[str, Any],
    test_row: dict[str, str],
) -> None:
    """Data-driven E2E flight search executing every valid row from test_data.csv."""
    tc_id = test_row["test_case_id"]
    request.node.tc_actual = ""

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

    has_return = bool(test_row["return_date"].strip())
    home.select_trip_type(round_trip=has_return)

    src_code = home.enter_source_city(test_row["source_city"])
    dst_code = home.enter_destination_city(test_row["destination_city"])
    home.select_departure_date(test_row["departure_date"])
    if has_return:
        home.select_return_date(test_row["return_date"])
    home.select_travellers(int(test_row["traveller_count"]))
    home.click_search()

    results = FlightResultsPage(driver, timeout=int(timeouts.get("explicit_wait", 20)) + 10)
    loaded = results.wait_for_results_to_load()
    matched, summary = results.verify_route_matches(
        source_city=test_row["source_city"],
        destination_city=test_row["destination_city"],
        source_code=src_code,
        destination_code=dst_code,
    )
    shot = capture_screenshot(driver, f"{tc_id}_results")
    request.node.tc_screenshot_path = shot

    assert loaded and matched, f"[{tc_id}] Flight search verification failed: {summary}"
    request.node.tc_actual = (
        f"[{tc_id}] Found {results.get_flight_count()} flights; route verified."
    )
