"""
Homepage and Navigation Test Suite (TC01 - TC05, TC15).

Validates Ixigo website availability, homepage title, Flights section
accessibility, From/To city input availability, and HTML reporting setup.
"""

from __future__ import annotations

from typing import Any

import pytest

from pages.home_page import HomePage
from utilities.data_reader import get_project_root
from utilities.screenshot import capture_screenshot


@pytest.mark.homepage
class TestIxigoHomepage:
    """Sequential homepage verification tests sharing one browser session."""

    @pytest.fixture(scope="class", autouse=True)
    @classmethod
    def setup_homepage(cls, class_driver: Any, app_config: dict[str, Any]) -> HomePage:
        """Open Ixigo and handle initial popups before verifying homepage controls."""
        timeouts = app_config.get("timeouts", {})
        page = HomePage(
            class_driver,
            timeout=int(timeouts.get("explicit_wait", 20)),
            short_wait=int(timeouts.get("short_wait", 5)),
        )
        page.open(app_config["base_url"])
        page.close_initial_popups()
        return page

    @pytest.mark.tc_meta(
        tc_id="TC01",
        description="Verify that the Ixigo website opens successfully.",
        expected="Browser navigates to https://www.ixigo.com/ without security or network errors.",
    )
    def test_tc01_open_ixigo_website(
        self,
        request: pytest.FixtureRequest,
        class_driver: Any,
        setup_homepage: HomePage,
    ) -> None:
        """TC01: Verify Ixigo URL loads cleanly."""
        if setup_homepage.is_blocked_or_error_page():
            shot = capture_screenshot(class_driver, "TC01_blocked_or_error")
            request.node.tc_screenshot_path = shot
            request.node.tc_actual = (
                f"Blocked or network error page encountered: title='{class_driver.title}'"
            )
            pytest.fail(request.node.tc_actual)

        current_url = class_driver.current_url.lower()
        assert "ixigo.com" in current_url, f"Unexpected URL: {current_url}"
        request.node.tc_actual = f"Opened {class_driver.current_url} successfully."

    @pytest.mark.tc_meta(
        tc_id="TC02",
        description="Verify that the homepage title is correct.",
        expected="Page title contains configured Ixigo keywords.",
    )
    def test_tc02_verify_homepage_title(
        self,
        request: pytest.FixtureRequest,
        app_config: dict[str, Any],
        setup_homepage: HomePage,
    ) -> None:
        """TC02: Verify homepage title contains expected brand keywords."""
        if setup_homepage.is_blocked_or_error_page():
            request.node.tc_actual = (
                f"Cannot verify title on blocked/error page: '{setup_homepage.get_title()}'"
            )
            pytest.fail(request.node.tc_actual)

        title = setup_homepage.get_title()
        keywords = app_config.get("expected_title_keywords", ["ixigo", "Flight"])
        matched = all(kw.lower() in title.lower() for kw in keywords)
        if not matched:
            request.node.tc_actual = f"Title '{title}' did not contain expected keywords {keywords}"
        assert matched, f"Unexpected homepage title: '{title}'"
        request.node.tc_actual = f"Verified homepage title: '{title}'"

    @pytest.mark.tc_meta(
        tc_id="TC03",
        description="Verify that the Flights section is accessible.",
        expected="Flights navigation tab is visible and enabled.",
    )
    def test_tc03_verify_flights_section_accessible(
        self,
        request: pytest.FixtureRequest,
        setup_homepage: HomePage,
    ) -> None:
        """TC03: Verify the Flights section is accessible on the homepage."""
        if setup_homepage.is_blocked_or_error_page():
            request.node.tc_actual = (
                f"Ixigo blocked or failed to load (title='{setup_homepage.get_title()}')."
            )
            pytest.fail(request.node.tc_actual)
        accessible = setup_homepage.is_flights_section_accessible()
        assert accessible, "Flights menu tab was not accessible."
        request.node.tc_actual = "Flights section tab is visible, enabled, and accessible."

    @pytest.mark.tc_meta(
        tc_id="TC04",
        description="Verify that the From city field is available.",
        expected="From city input field is displayed and enabled.",
    )
    def test_tc04_verify_from_city_field_available(
        self,
        request: pytest.FixtureRequest,
        setup_homepage: HomePage,
    ) -> None:
        """TC04: Verify the From city field is available."""
        if setup_homepage.is_blocked_or_error_page():
            request.node.tc_actual = (
                f"Ixigo blocked or failed to load (title='{setup_homepage.get_title()}')."
            )
            pytest.fail(request.node.tc_actual)
        available = setup_homepage.is_from_city_available()
        assert available, "From city field is not available."
        request.node.tc_actual = "From city field is displayed and enabled."

    @pytest.mark.tc_meta(
        tc_id="TC05",
        description="Verify that the To city field is available.",
        expected="To city input field is displayed and enabled.",
    )
    def test_tc05_verify_to_city_field_available(
        self,
        request: pytest.FixtureRequest,
        setup_homepage: HomePage,
    ) -> None:
        """TC05: Verify the To city field is available."""
        if setup_homepage.is_blocked_or_error_page():
            request.node.tc_actual = (
                f"Ixigo blocked or failed to load (title='{setup_homepage.get_title()}')."
            )
            pytest.fail(request.node.tc_actual)
        available = setup_homepage.is_to_city_available()
        assert available, "To city field is not available."
        request.node.tc_actual = "To city field is displayed and enabled."


@pytest.mark.reporting
@pytest.mark.tc_meta(
    tc_id="TC15",
    description="Generate a final test execution report.",
    expected="Pytest-HTML plugin and reports/ directory are configured to generate report.html.",
)
def test_tc15_verify_html_report_configuration(
    request: pytest.FixtureRequest,
    app_config: dict[str, Any],
) -> None:
    """TC15: Verify HTML reporting configuration and output directory."""
    reports_dir = get_project_root() / app_config.get("paths", {}).get("reports_dir", "reports")
    assert reports_dir.exists() and reports_dir.is_dir(), "Reports directory is missing."
    html_plugin = request.config.pluginmanager.get_plugin("html")
    assert html_plugin is not None, "pytest-html plugin is not loaded."
    request.node.tc_actual = f"pytest-html plugin active; report destination '{reports_dir}' ready."
