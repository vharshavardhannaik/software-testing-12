"""
Flight Search Results Page Object (POM) for Ixigo.

Encapsulates verification of flight listing results and validation that
displayed route details match the source and destination inputs.
"""

from __future__ import annotations

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait


class FlightResultsPage:
    """Page Object representing the Ixigo Flight Search Results Page."""

    FLIGHT_CARDS = (
        By.XPATH,
        "//button[normalize-space()='Book'] | //*[@data-testid='pricing']",
    )
    BOOK_BUTTONS = (By.XPATH, "//button[normalize-space()='Book']")
    RESULTS_FROM_FIELD = (By.XPATH, "//*[@data-testid='originId']")
    RESULTS_TO_FIELD = (By.XPATH, "//*[@data-testid='destinationId']")

    def __init__(self, driver: WebDriver, timeout: int = 25) -> None:
        """Initialize FlightResultsPage with active WebDriver and explicit wait."""
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    def _count_visible(self, locator: tuple[str, str]) -> int:
        """Count visible elements safely even while React updates flight results."""
        count = 0
        for el in self.driver.find_elements(*locator):
            try:
                if el.is_displayed():
                    count += 1
            except StaleElementReferenceException:
                continue
        return count

    def wait_for_results_to_load(self) -> bool:
        """
        Wait until Ixigo navigates to the flight search results page
        and displays at least one flight listing card.
        """
        self.wait.until(lambda d: "search/result/flight" in d.current_url.lower())
        try:
            WebDriverWait(
                self.driver,
                self.timeout,
                ignored_exceptions=(StaleElementReferenceException,),
            ).until(lambda d: self._count_visible(self.FLIGHT_CARDS) > 0)
            return True
        except TimeoutException:
            return False

    def get_flight_count(self) -> int:
        """Return the number of visible flight result cards / Book actions."""
        for _ in range(3):
            try:
                book_count = self._count_visible(self.BOOK_BUTTONS)
                if book_count > 0:
                    return book_count
                return self._count_visible(self.FLIGHT_CARDS)
            except StaleElementReferenceException:
                continue
        return 0

    def verify_route_matches(
        self,
        source_city: str,
        destination_city: str,
        source_code: str = "",
        destination_code: str = "",
    ) -> tuple[bool, str]:
        """
        Verify that the source and destination displayed on the search results
        page (and URL parameters) match the external input values.

        Returns (matched: bool, observed_summary: str).
        """
        current_url = self.driver.current_url
        from_val = ""
        to_val = ""
        try:
            from_val = next(
                (
                    el.text.strip()
                    for el in self.driver.find_elements(*self.RESULTS_FROM_FIELD)
                    if el.is_displayed()
                ),
                "",
            )
            to_val = next(
                (
                    el.text.strip()
                    for el in self.driver.find_elements(*self.RESULTS_TO_FIELD)
                    if el.is_displayed()
                ),
                "",
            )
        except Exception:
            pass

        combined_source = f"{from_val} {current_url}".lower()
        combined_dest = f"{to_val} {current_url}".lower()

        src_tokens = [tok.lower() for tok in (source_city, source_code) if tok.strip()]
        dst_tokens = [tok.lower() for tok in (destination_city, destination_code) if tok.strip()]

        src_match = any(tok in combined_source for tok in src_tokens)
        dst_match = any(tok in combined_dest for tok in dst_tokens)

        summary = f"URL={current_url} | From='{from_val}' | To='{to_val}'"
        return (src_match and dst_match), summary
