"""
Home Page Object (POM) for Ixigo.

Encapsulates all web elements and user interactions on the Ixigo
homepage flight search widget, using Selenium WebDriverWait and
ExpectedConditions for reliable synchronization.
"""

from __future__ import annotations

import time
from datetime import datetime
from typing import Tuple

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class HomePage:
    """Page Object representing the Ixigo Homepage & Flight Search Widget."""

    # --- Locators (XPath and CSS Selectors) ---
    PROMO_IFRAME = (By.ID, "wiz-iframe-intent")
    PROMO_CLOSE_BUTTON = (By.ID, "closeButton")

    FLIGHTS_MENU_TAB = (
        By.XPATH,
        "//a[contains(@href,'/flights') and contains(normalize-space(),'Flights')]",
    )
    ONE_WAY_TAB = (By.XPATH, "//button[@role='tab' and normalize-space()='One Way']")
    ROUND_TRIP_TAB = (By.XPATH, "//button[@role='tab' and normalize-space()='Round Trip']")

    FROM_CITY_TRIGGER = (
        By.XPATH,
        "//p[normalize-space()='From']/ancestor::div[2]",
    )
    FROM_CITY_VALUE = (By.XPATH, "//*[@data-testid='originId']")

    TO_CITY_TRIGGER = (
        By.XPATH,
        "//span[normalize-space()='To']/ancestor::div[3] | //*[@data-testid='destinationId']/ancestor::div[3]",
    )
    TO_CITY_VALUE = (By.XPATH, "//*[@data-testid='destinationId']")

    VISIBLE_TEXT_INPUTS = (
        By.XPATH,
        "//input[not(@type='hidden') and not(@type='checkbox') and not(@type='radio')]",
    )
    SUGGESTION_ITEMS = (
        By.XPATH,
        "//div[contains(@class,'hover:bg-primary-over')]",
    )

    DEPARTURE_TRIGGER = (
        By.XPATH,
        "//p[normalize-space()='Departure']/ancestor::div[2]",
    )
    RETURN_TRIGGER = (
        By.XPATH,
        "//span[normalize-space()='Return']/ancestor::div[2] | //p[normalize-space()='Return']/ancestor::div[2]",
    )
    NEXT_MONTH_BUTTON = (
        By.XPATH,
        "//button[contains(@class,'react-calendar__navigation__next-button')]",
    )

    TRAVELLERS_TRIGGER = (
        By.XPATH,
        "//p[normalize-space()='Travellers & Class']/ancestor::div[2]",
    )
    TRAVELLER_DONE_BUTTON = (By.XPATH, "//button[normalize-space()='Done']")
    SEARCH_BUTTON = (By.XPATH, "//button[normalize-space()='Search']")

    VALIDATION_ERROR_BANNER = (
        By.XPATH,
        "//*[contains(@class,'error') or contains(text(),'cannot be same') or contains(text(),'Please select')]",
    )

    def __init__(self, driver: WebDriver, timeout: int = 20, short_wait: int = 5) -> None:
        """Initialize HomePage with an active WebDriver and configured wait timeouts."""
        self.driver = driver
        self.timeout = timeout
        self.short_wait = short_wait
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url: str) -> None:
        """Navigate to the Ixigo URL loaded from config.json."""
        self.driver.get(url)

    def get_title(self) -> str:
        """Return the current browser page title."""
        return self.driver.title

    def is_blocked_or_error_page(self) -> bool:
        """Detect browser network errors or security/CAPTCHA block pages."""
        body_text = ""
        try:
            body_text = self.driver.find_element(By.TAG_NAME, "body").text
        except Exception:
            pass
        error_markers = (
            "ERR_HTTP2_PROTOCOL_ERROR",
            "This site can’t be reached",
            "This site can't be reached",
            "Access Denied",
            "Verify you are human",
        )
        return any(marker in body_text for marker in error_markers)

    def close_initial_popups(self) -> bool:
        """
        Dismiss Ixigo's CleverTap promotional iframe popup if it appears.

        Returns True if a popup was found and closed, False otherwise.
        """
        try:
            iframe = WebDriverWait(self.driver, self.short_wait).until(
                EC.presence_of_element_located(self.PROMO_IFRAME)
            )
            self.driver.switch_to.frame(iframe)
            close_btn = WebDriverWait(self.driver, self.short_wait).until(
                EC.element_to_be_clickable(self.PROMO_CLOSE_BUTTON)
            )
            close_btn.click()
            self.driver.switch_to.default_content()
            return True
        except Exception:
            try:
                self.driver.switch_to.default_content()
            except Exception:
                pass
            return False

    def _get_visible_element(self, locator: Tuple[str, str]) -> WebElement:
        """Wait for at least one matching element to be displayed and return the first visible one."""
        def _find_visible(driver: WebDriver) -> WebElement | bool:
            for el in driver.find_elements(*locator):
                try:
                    if el.is_displayed():
                        return el
                except StaleElementReferenceException:
                    continue
            return False

        result = self.wait.until(_find_visible)
        return result  # type: ignore[return-value]

    def _safe_click(self, locator: Tuple[str, str]) -> None:
        """Locate the visible element, dismiss any popup if needed, and click it."""
        for _ in range(3):
            element = self._get_visible_element(locator)
            try:
                element.click()
                return
            except ElementClickInterceptedException:
                self.close_initial_popups()
                element = self._get_visible_element(locator)
                self.driver.execute_script("arguments[0].click();", element)
                return
            except StaleElementReferenceException:
                continue
        element = self._get_visible_element(locator)
        self.driver.execute_script("arguments[0].click();", element)

    def is_flights_section_accessible(self) -> bool:
        """Verify that the Flights tab is visible and enabled on Ixigo."""
        flights_tab = self._get_visible_element(self.FLIGHTS_MENU_TAB)
        return flights_tab.is_displayed() and flights_tab.is_enabled()

    def is_from_city_available(self) -> bool:
        """Verify that the From city container is displayed and enabled."""
        from_field = self._get_visible_element(self.FROM_CITY_TRIGGER)
        return from_field.is_displayed() and from_field.is_enabled()

    def is_to_city_available(self) -> bool:
        """Verify that the To city container is displayed and enabled."""
        to_field = self._get_visible_element(self.TO_CITY_TRIGGER)
        return to_field.is_displayed() and to_field.is_enabled()

    def select_trip_type(self, round_trip: bool) -> None:
        """Select Round Trip or One Way tab based on whether a return date is provided."""
        locator = self.ROUND_TRIP_TAB if round_trip else self.ONE_WAY_TAB
        self._safe_click(locator)

    def _get_active_city_input(self) -> WebElement:
        """Return the currently visible text input inside the active city picker."""
        def _find_input(driver: WebDriver) -> WebElement | bool:
            visible = [
                el for el in driver.find_elements(*self.VISIBLE_TEXT_INPUTS) if el.is_displayed()
            ]
            return visible[-1] if visible else False

        return WebDriverWait(self.driver, self.short_wait).until(_find_input)  # type: ignore[return-value]

    def _enter_city(
        self,
        trigger_locator: Tuple[str, str],
        city_name: str,
        open_trigger: bool = True,
    ) -> str:
        """
        Open a city input if not already open, type the city name using send_keys(),
        and select the matching autocomplete suggestion. Returns the airport code (e.g. 'DEL').
        """
        if open_trigger:
            self._safe_click(trigger_locator)

        try:
            input_box = self._get_active_city_input()
        except TimeoutException:
            self._safe_click(trigger_locator)
            input_box = self._get_active_city_input()

        # Use Ctrl+A + Backspace so React controlled inputs clear cleanly
        input_box.send_keys(Keys.CONTROL, "a")
        input_box.send_keys(Keys.BACK_SPACE)
        input_box.send_keys(city_name)
        # Allow Ixigo's debounced autosuggest list to finish re-rendering
        time.sleep(0.6)

        lower_city = city_name.strip().lower()
        try:
            WebDriverWait(self.driver, self.short_wait).until(
                lambda d: any(
                    el.is_displayed() and lower_city in el.text.lower()
                    for el in d.find_elements(*self.SUGGESTION_ITEMS)
                )
            )
        except TimeoutException as exc:
            raise NoSuchElementException(
                f"No city autocomplete suggestion matched '{city_name}'."
            ) from exc

        for _ in range(3):
            try:
                suggestions = [
                    el
                    for el in self.driver.find_elements(*self.SUGGESTION_ITEMS)
                    if el.is_displayed()
                ]
                chosen_el = next(
                    (item for item in suggestions if lower_city in item.text.lower()),
                    None,
                )
                if chosen_el is None:
                    raise NoSuchElementException(
                        f"No city autocomplete suggestion matched '{city_name}'."
                    )

                selected_code = chosen_el.text.splitlines()[0].strip()
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'nearest'});", chosen_el)
                try:
                    chosen_el.click()
                except ElementClickInterceptedException:
                    self.close_initial_popups()
                    self.driver.execute_script("arguments[0].click();", chosen_el)
                return selected_code
            except StaleElementReferenceException:
                time.sleep(0.3)
                continue

        raise NoSuchElementException(
            f"City autocomplete suggestion kept refreshing for '{city_name}'."
        )

    def enter_source_city(self, source_city: str) -> str:
        """Enter and select the source city from external test data."""
        return self._enter_city(self.FROM_CITY_TRIGGER, source_city, open_trigger=True)

    def enter_destination_city(self, destination_city: str) -> str:
        """Enter and select the destination city from external test data."""
        if not destination_city.strip():
            raise ValueError("Destination city is empty.")
        # Ixigo often auto-focuses the To input immediately after From selection
        already_open = any(
            el.is_displayed() for el in self.driver.find_elements(*self.VISIBLE_TEXT_INPUTS)
        )
        return self._enter_city(
            self.TO_CITY_TRIGGER,
            destination_city,
            open_trigger=not already_open,
        )

    def get_selected_from_value(self) -> str:
        """Read the currently selected value displayed in the From city field."""
        return self._get_visible_element(self.FROM_CITY_VALUE).text.strip()

    def get_selected_to_value(self) -> str:
        """Read the currently selected value displayed in the To city field."""
        return self._get_visible_element(self.TO_CITY_VALUE).text.strip()

    @staticmethod
    def _format_aria_date(date_str: str) -> str:
        """
        Convert YYYY-MM-DD date string from test_data.csv into Ixigo's
        react-calendar abbr aria-label format (e.g., 'January 15, 2027').
        """
        parsed = datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return f"{parsed.strftime('%B')} {parsed.day}, {parsed.year}"

    def _select_calendar_date(self, date_str: str, trigger_locator: Tuple[str, str]) -> None:
        """Open the calendar if needed, navigate months, and click the target date."""
        aria_label = self._format_aria_date(date_str)
        day_locator = (
            By.XPATH,
            f"//button[not(@disabled) and .//abbr[@aria-label='{aria_label}']]",
        )

        # Open calendar if no visible calendar days are currently rendered
        calendar_visible = any(
            el.is_displayed() for el in self.driver.find_elements(By.XPATH, "//abbr[@aria-label]")
        )
        if not calendar_visible:
            self._safe_click(trigger_locator)

        # Navigate forward up to 12 months until the target date appears
        for _ in range(12):
            matches = [el for el in self.driver.find_elements(*day_locator) if el.is_displayed()]
            if matches:
                try:
                    matches[0].click()
                except ElementClickInterceptedException:
                    self.close_initial_popups()
                    self.driver.execute_script("arguments[0].click();", matches[0])
                return
            self._safe_click(self.NEXT_MONTH_BUTTON)

        raise TimeoutException(f"Could not find selectable calendar date '{aria_label}'.")

    def select_departure_date(self, departure_date: str) -> None:
        """Select the departure date using value from test_data.csv."""
        self._select_calendar_date(departure_date, self.DEPARTURE_TRIGGER)

    def select_return_date(self, return_date: str) -> None:
        """Select the return date when provided in test_data.csv."""
        if not return_date.strip():
            return
        self._select_calendar_date(return_date, self.RETURN_TRIGGER)

    def select_travellers(self, traveller_count: int) -> None:
        """Open the Travellers & Class popover, select adult count, and click Done."""
        if traveller_count < 1 or traveller_count > 9:
            raise ValueError(f"Unsupported adult traveller count: {traveller_count}")

        # Dismiss any open calendar popover before opening Travellers & Class
        if any(
            el.is_displayed() for el in self.driver.find_elements(By.XPATH, "//abbr[@aria-label]")
        ):
            try:
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(0.3)
            except Exception:
                pass
            if any(
                el.is_displayed()
                for el in self.driver.find_elements(By.XPATH, "//abbr[@aria-label]")
            ):
                # Click outside the calendar (on the page header / widget title) to close it
                try:
                    header = self.driver.find_element(
                        By.XPATH, "//*[contains(text(),'Book International')]"
                    )
                    header.click()
                    time.sleep(0.3)
                except Exception:
                    pass

        for _ in range(3):
            self._safe_click(self.TRAVELLERS_TRIGGER)
            time.sleep(0.4)
            if any(
                el.is_displayed()
                for el in self.driver.find_elements(*self.TRAVELLER_DONE_BUTTON)
            ):
                break

        # First visible button matching the count belongs to the Adults row
        adult_locator = (By.XPATH, f"//button[normalize-space()='{traveller_count}']")
        self._safe_click(adult_locator)
        self._safe_click(self.TRAVELLER_DONE_BUTTON)

    def click_search(self) -> None:
        """Click the Search button on the Ixigo flight search widget."""
        self._safe_click(self.SEARCH_BUTTON)

    def get_validation_error_text(self) -> str:
        """Return visible validation error text on the search widget, if any."""
        try:
            err = WebDriverWait(self.driver, self.short_wait).until(
                lambda d: next(
                    (
                        el.text.strip()
                        for el in d.find_elements(*self.VALIDATION_ERROR_BANNER)
                        if el.is_displayed() and el.text.strip()
                    ),
                    "",
                )
            )
            return err
        except TimeoutException:
            return ""
