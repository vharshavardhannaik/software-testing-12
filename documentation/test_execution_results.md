# Test Execution Results Report

## 1. Execution Environment

- **Target Application:** Ixigo (`https://www.ixigo.com/`)
- **Execution Timestamp:** `2026-12-14 18:36:26` (Duration: `117.88s`)
- **Command Executed:**
  ```powershell
  python -m pytest -v --html=reports/report.html --self-contained-html
  ```
- **Platform:** Windows 11 (`win32`)
- **Python Version:** `3.14.2`
- **Frameworks:** `pytest 9.2.0`, `pytest-html 4.2.0`, `selenium 4.55.0`, `pandas 3.1.2`
- **Browser:** Google Chrome `158.0.8127.89`
- **HTML Report Generated:** `reports/report.html` (`1,858,771` bytes, self-contained)

---

## 2. Summary Metrics

| Metric | Count |
| :--- | :---: |
| **Total Test Items Collected** | 19 |
| **Passed** | 19 |
| **Failed** | 0 |
| **Setup Errors** | 0 |

---

## 3. Detailed Test Execution Table

| # | Pytest Item / Test Case ID | Outcome | Actual Result Observed |
| :---: | :--- | :---: | :--- |
| 1 | `TC06` (`TestFlightSearchFlow::test_tc06_enter_source_and_destination_from_csv`) | **PASSED** | Entered `From='Delhi'` (`DEL`) and `To='Mumbai'` (`BOM`) from `test_data.csv` |
| 2 | `TC07` (`TestFlightSearchFlow::test_tc07_select_departure_date`) | **PASSED** | Selected departure date `2027-01-15` (`January 15, 2027`) |
| 3 | `TC08` (`TestFlightSearchFlow::test_tc08_select_return_date_if_required`) | **PASSED** | Skipped return date for One-Way CSV row (`TC_SEARCH_01`) |
| 4 | `TC09` (`TestFlightSearchFlow::test_tc09_select_travellers`) | **PASSED** | Applied `1` adult traveller from `test_data.csv` |
| 5 | `TC10` (`TestFlightSearchFlow::test_tc10_click_search_button`) | **PASSED** | Clicked `Search` button and navigated to results URL |
| 6 | `TC11` (`TestFlightSearchFlow::test_tc11_verify_flight_results_displayed`) | **PASSED** | Displayed live flight listing cards and `Book` buttons |
| 7 | `TC12` (`TestFlightSearchFlow::test_tc12_verify_source_and_destination_match_results`) | **PASSED** | Results header (`DEL - New Delhi` -> `BOM - Mumbai`) and URL matched CSV input |
| 8 | `TC14` (`TestFlightSearchFlow::test_tc14_capture_execution_screenshot`) | **PASSED** | Captured `TC14_flight_search_execution_20261214_183646.png` (`284,915` bytes) |
| 9 | `TC06-TC12 (CSV)` (`test_csv_driven_flight_search_end_to_end[TC_SEARCH_01]`) | **PASSED** | One-Way `DEL -> BOM` verified, screenshot saved |
| 10 | `TC06-TC12 (CSV)` (`test_csv_driven_flight_search_end_to_end[TC_SEARCH_02]`) | **PASSED** | Round-Trip `BLR <-> HYD` (`2027-01-20` to `2027-01-25`, 2 adults) verified |
| 11 | `TC01` (`TestIxigoHomepage::test_tc01_open_ixigo_website`) | **PASSED** | Opened `https://www.ixigo.com/` without errors |
| 12 | `TC02` (`TestIxigoHomepage::test_tc02_verify_homepage_title`) | **PASSED** | Verified title: `ixigo - Best Travel Website, Book Flights, Trains, Hotels & Buses` |
| 13 | `TC03` (`TestIxigoHomepage::test_tc03_verify_flights_section_accessible`) | **PASSED** | Flights section tab visible, enabled, and accessible |
| 14 | `TC04` (`TestIxigoHomepage::test_tc04_verify_from_city_field_available`) | **PASSED** | From city field visible and enabled |
| 15 | `TC05` (`TestIxigoHomepage::test_tc05_verify_to_city_field_available`) | **PASSED** | To city field visible and enabled |
| 16 | `TC15` (`test_tc15_verify_html_report_configuration`) | **PASSED** | `pytest-html` plugin active and `reports/report.html` generated |
| 17 | `TC13` (`test_tc13_invalid_or_missing_input_handling[TC_INVALID_01]`) | **PASSED** | Same-city search (`Delhi -> Delhi`) prevented from navigating to results |
| 18 | `TC13` (`test_tc13_invalid_or_missing_input_handling[TC_INVALID_02]`) | **PASSED** | Missing destination (`Mumbai -> ''`) rejected cleanly |
| 19 | `TC13` (`test_tc13_invalid_or_missing_input_handling[TC_INVALID_03]`) | **PASSED** | Invalid city (`XyzInvalidCity123`) produced no valid airport match |

---

## 4. Locator Maintenance Guide

All web element locators are centralized in two files:
1. `pages/home_page.py` (`HomePage` class constants: `PROMO_IFRAME`, `PROMO_CLOSE_BUTTON`, `FLIGHTS_MENU_TAB`, `FROM_CITY_TRIGGER`, `TO_CITY_TRIGGER`, `SUGGESTION_ITEMS`, `DEPARTURE_TRIGGER`, `RETURN_TRIGGER`, `TRAVELLERS_TRIGGER`, `SEARCH_BUTTON`).
2. `pages/flight_page.py` (`FlightResultsPage` class constants: `FLIGHT_CARDS`, `BOOK_BUTTONS`, `RESULTS_FROM_FIELD`, `RESULTS_TO_FIELD`).

If Ixigo updates a button or field in the future:
1. Open `https://www.ixigo.com/` in Chrome, right-click the element, and click **Inspect**.
2. Copy the updated `data-testid` or stable XPath/CSS selector.
3. Update only the corresponding tuple in `pages/home_page.py` or `pages/flight_page.py` without modifying any test files in `tests/`.
