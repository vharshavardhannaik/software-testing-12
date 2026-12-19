# Ixigo Website Automation Testing Using Selenium WebDriver

**College Mini-Project Report**

---

## 1. Introduction

Web applications in the travel and e-commerce domain undergo frequent UI updates, dynamic pricing changes, and complex client-side interactions such as autocomplete dropdowns, multi-month calendar widgets, and promotional modal popups. Manual regression testing of every flight search combination is repetitive, time-consuming, and error-prone.

This mini-project implements an automated, data-driven UI testing framework for the **Ixigo** flight search workflow (`https://www.ixigo.com/`) using **Python 3**, **Selenium WebDriver**, **Pytest**, **pytest-html**, **Pandas**, and the **Page Object Model (POM)** design pattern. All testing is strictly **non-destructive**: it verifies homepage availability, form controls, data-driven one-way and round-trip flight searches, input validation, screenshot capture, and HTML test reporting without executing any real bookings or payments.

---

## 2. Problem Statement

Testing flight search workflows manually across multiple source/destination city pairs, one-way and round-trip date combinations, traveller counts, and invalid input cases requires repeated manual browser effort. Additionally:
- Hardcoding test values inside test scripts makes maintenance difficult whenever test scenarios change.
- Dynamic React elements (iframe promotional popups, debounced autosuggest dropdowns, multi-month calendar overlays, progressive flight result cards) frequently cause flaky scripts if proper explicit waits (`WebDriverWait`) and Page Object abstractions are not used.
- College and industry QA workflows require structured test documentation, screenshot evidence, and consolidated HTML execution reports.

---

## 3. Project Objectives

1. Design and build a clean, maintainable **Page Object Model (POM)** automation framework in Python using Selenium WebDriver.
2. Externalize all configuration settings (`config/config.json`) and test inputs (`test_data/test_data.csv`) so zero test data is hardcoded in Python scripts.
3. Automate **15 defined test scenarios (`TC01`–`TC15`)** covering Ixigo homepage verification, CSV-driven one-way and round-trip flight search, route validation, negative input handling, screenshot capture, and automated HTML reporting.
4. Implement reliable synchronization using `WebDriverWait` and `ExpectedConditions`, stale-element retry handling, structured exception handling, and automatic failure screenshot capture.
5. Generate a self-contained `pytest-html` execution report (`reports/report.html`) displaying project metadata, test case IDs, descriptions, expected vs. actual results, pass/fail status, timestamps, and screenshots.

---

## 4. Scope of the Project

### In Scope
- Automated testing of the Ixigo homepage (`https://www.ixigo.com/`).
- Dismissing promotional iframe popups (`#wiz-iframe-intent`) when present.
- Verifying the Flights navigation tab, From city field, and To city field.
- Data-driven one-way and round-trip flight search using external CSV inputs (source city, destination city, departure date, optional return date, traveller count).
- Verifying search results load (`search/result/flight`) and match the requested source and destination route.
- Negative/validation testing for same-city, missing destination, and invalid city inputs.
- Execution screenshot capture (`screenshots/`) and self-contained HTML reporting (`reports/report.html`).

### Out of Scope (Strict Safety Boundaries)
- Completing flight bookings, passenger PII entry, seat selection, or payment gateway transactions.
- Bypassing CAPTCHAs or website security controls.

---

## 5. Software and Hardware Requirements

### Software Requirements
- **Operating System:** Windows 10 / Windows 11 (verified on Windows 11)
- **Programming Language:** Python 3.14.2 (compatible with Python 3.10+)
- **Browser:** Google Chrome (tested with Chrome `158.0.8127.89`)
- **Python Libraries (`requirements.txt`):**
  - `selenium>=4.20.0` (verified with `4.55.0`, includes Selenium Manager for automatic ChromeDriver management)
  - `pytest>=8.0.0` (verified with `9.2.0`)
  - `pytest-html>=4.1.1` (verified with `4.2.0`)
  - `pandas>=2.2.0` (verified with `3.1.2`)
- **IDE / Editor:** VS Code / PyCharm / Antigravity IDE

### Hardware Requirements
- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher
- **RAM:** Minimum 4 GB (8 GB recommended)
- **Disk Space:** Minimum 500 MB free space for Python packages, ChromeDriver cache, reports, and screenshots
- **Network:** Active broadband internet connection to reach `https://www.ixigo.com/`

---

## 6. Tools and Technologies

| Category | Tool / Technology | Purpose |
| :--- | :--- | :--- |
| Language | Python 3 | Core scripting and test framework language |
| Browser Automation | Selenium WebDriver | Driving Chrome, locating elements, clicks, typing, waits |
| Test Runner | Pytest | Test discovery, fixtures, parameterization, assertions |
| Reporting | `pytest-html` | Generating self-contained HTML test execution reports |
| Data Handling | Pandas + JSON | Reading external `test_data.csv` and `config.json` |
| Design Pattern | Page Object Model (POM) | Separating page locators/actions from test assertions |
| Browser | Google Chrome | Target browser for executing UI automation |

---

## 7. System Architecture

The framework follows a layered **Page Object Model (POM)** architecture separating configuration, test data, reusable utilities, page abstractions, and Pytest test suites:

```mermaid
flowchart TD
    Config["config/config.json"] --> DataReader["utilities/data_reader.py"]
    CSV["test_data/test_data.csv"] --> DataReader
    DataReader --> Conftest["conftest.py (Fixtures & HTML Hooks)"]
    DriverFactory["utilities/driver_factory.py"] --> Conftest
    Screenshot["utilities/screenshot.py"] --> Conftest
    Conftest --> Tests["tests/ (test_homepage, test_flight_search, test_validation)"]
    Tests --> HomePage["pages/home_page.py"]
    Tests --> FlightPage["pages/flight_page.py"]
    HomePage --> Browser["Chrome WebDriver -> Ixigo"]
    FlightPage --> Browser
    Conftest --> Report["reports/report.html & screenshots/*.png"]
```

---

## 8. Project Folder Structure

```text
Ixigo_Automation/
│
├── config/
│   └── config.json                  # URL (ixigo.com), browser options, timeouts, paths
│
├── test_data/
│   └── test_data.csv                # External flight search & negative test data
│
├── pages/
│   ├── __init__.py
│   ├── home_page.py                 # HomePage POM (popups, cities, dates, travellers, search)
│   └── flight_page.py               # FlightResultsPage POM (cards & route verification)
│
├── tests/
│   ├── __init__.py
│   ├── test_homepage.py             # TC01 - TC05, TC15
│   ├── test_flight_search.py        # TC06 - TC12, TC14, plus CSV-driven E2E test
│   └── test_validation.py           # TC13 (same-city, missing, invalid city cases)
│
├── utilities/
│   ├── __init__.py
│   ├── driver_factory.py            # Chrome WebDriver setup from config.json
│   ├── data_reader.py               # JSON config & Pandas CSV loader
│   └── screenshot.py                # Timestamped PNG screenshot utility
│
├── reports/
│   └── report.html                  # Generated pytest-html self-contained report
│
├── screenshots/                     # Captured execution PNG screenshots
│
├── documentation/
│   ├── project_report.md            # Complete mini-project report
│   ├── test_cases.md                 # Detailed test case specification
│   └── test_execution_results.md    # Actual observed run results & execution metrics
│
├── conftest.py                      # Pytest fixtures, failure screenshots, HTML columns
├── pytest.ini                       # Pytest configuration & default HTML report options
├── requirements.txt                 # Python dependencies
└── README.md                        # Setup, execution, and faculty demo guide
```

---

## 9. Test Case Descriptions

| Test Case ID | Module | Test Case Description | Input Data Source | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC01** | Homepage | Verify that the Ixigo website opens successfully. | `config.json` (`base_url`) | Browser loads `https://www.ixigo.com/` without network or security errors. |
| **TC02** | Homepage | Verify that the homepage title is correct. | `config.json` (`expected_title_keywords`) | Page title contains expected brand/travel keywords (`ixigo`, `Flight`). |
| **TC03** | Homepage | Verify that the Flights section is accessible. | Homepage UI | Flights tab (`//a[contains(@href,'/flights')]`) is displayed and enabled. |
| **TC04** | Homepage | Verify that the From city field is available. | Homepage UI | From city field is displayed and enabled. |
| **TC05** | Homepage | Verify that the To city field is available. | Homepage UI | To city field is displayed and enabled. |
| **TC06** | Flight Search | Enter source and destination cities from `test_data.csv`. | `test_data.csv` (`source_city`, `destination_city`) | Autocomplete selects matching source and destination airport entries. |
| **TC07** | Flight Search | Select the departure date using external test data. | `test_data.csv` (`departure_date`) | Calendar navigates to the target month and selects the specified departure date. |
| **TC08** | Flight Search | Select the return date if required. | `test_data.csv` (`return_date`) | Return date is selected for Round Trip rows and skipped for One Way rows. |
| **TC09** | Flight Search | Select the number of travellers. | `test_data.csv` (`traveller_count`) | Adult traveller count is selected and applied in the Travellers & Class popover. |
| **TC10** | Flight Search | Click the Search button. | Homepage UI | Search button submits query and redirects toward `search/result/flight`. |
| **TC11** | Flight Search | Verify that flight search results are displayed. | Results Page UI | One or more flight listing cards / `Book` actions are rendered on the results page. |
| **TC12** | Flight Search | Verify source and destination in results match input data. | `test_data.csv` + Results Page | Results header / URL parameters match input source and destination cities/codes. |
| **TC13** | Validation | Verify invalid or missing input is handled appropriately. | `test_data.csv` (`TC_INVALID_01`–`03`) | Same-city search stays on search widget; missing or invalid city raises clean validation failure. |
| **TC14** | Reporting | Capture screenshots of test execution. | Active WebDriver | Timestamped PNG screenshot is saved inside `screenshots/` and attached to HTML report. |
| **TC15** | Reporting | Generate a final test execution report. | `pytest-html` + `conftest.py` | Self-contained `reports/report.html` is generated with custom test case columns. |

---

## 10. Test Execution Procedure

1. Open PowerShell or Command Prompt and navigate to the project folder (`c:\stem\Ixigo_Automation`).
2. Install required dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Inspect or update external inputs if needed in `config/config.json` and `test_data/test_data.csv` (ensure dates are valid future dates).
4. Execute the test suite and generate the HTML report:
   ```powershell
   python -m pytest -v --html=reports/report.html --self-contained-html
   ```
5. Review console summary, open `reports/report.html` in any browser, and inspect PNG screenshots inside `screenshots/`.

---

## 11. Actual Test Execution Results

### Full Pytest Suite Run Summary (`2026-12-14 18:36:26`)
- **Command Executed:** `python -m pytest -v --html=reports/report.html --self-contained-html`
- **Total Collected Items:** `19` (covering `TC01`–`TC15` plus parameterized CSV rows)
- **Execution Duration:** `117.88s` (`0:01:57`)
- **Observed Outcome:** **`19 passed, 0 failed, 0 errors`**
  - **Homepage Tests (`TC01`–`TC05`, `TC15`):** All 6 tests passed against `https://www.ixigo.com/` (`ixigo - Best Travel Website, Book Flights, Trains, Hotels & Buses`).
  - **Flight Search Flow (`TC06`–`TC12`, `TC14`):** All 8 sequential tests passed (`DEL - New Delhi` to `BOM - Mumbai` on `2027-01-15` for `1` adult, displaying live flights).
  - **CSV-Driven End-to-End (`TC_SEARCH_01` & `TC_SEARCH_02`):** Both One-Way (`Delhi -> Mumbai`, 1 adult) and Round-Trip (`Bengaluru -> Hyderabad`, `2027-01-20` to `2027-01-25`, 2 adults) passed and verified live flight cards.
  - **Negative / Input Validation (`TC_INVALID_01`–`03`):** All 3 negative cases passed cleanly.

See [`documentation/test_execution_results.md`](test_execution_results.md) for the complete item-by-item breakdown.

---

## 12. Screenshots

All execution screenshots captured during the final passing run are stored in `screenshots/`:
- `TC14_flight_search_execution_20261214_183646.png` (`284,915` bytes)
- `TC_SEARCH_01_results_20261214_183703.png` (`285,928` bytes — One-Way `DEL -> BOM`)
- `TC_SEARCH_02_results_20261214_183727.png` (`225,425` bytes — Round-Trip `BLR <-> HYD`)
- `TC13_TC_INVALID_01_20261214_183755.png` (`207,537` bytes)
- `TC13_TC_INVALID_02_20261214_183806.png` (`181,422` bytes)
- `TC13_TC_INVALID_03_20261214_183821.png` (`167,791` bytes)

These screenshots are also embedded directly inside `reports/report.html` (`1,858,771` bytes).

---

## 13. Advantages

1. **Zero Hardcoded Data:** Cities, dates, traveller counts, URLs, and timeouts are cleanly externalized in `test_data.csv` and `config.json`.
2. **Maintainable POM Design:** UI locators live solely inside `pages/home_page.py` and `pages/flight_page.py`; UI updates require changes in only one place without rewriting test scripts.
3. **Resilient Synchronization:** Uses `WebDriverWait`, `ExpectedConditions`, React `Ctrl+A` input clearing, and `StaleElementReferenceException` handling instead of brittle fixed sleeps.
4. **Rich Diagnostics:** Failure and execution screenshots are captured automatically and embedded into a single portable `report.html`.
5. **Safe & Non-Destructive:** Stops at flight search results verification without creating bookings or touching payments.

---

## 14. Limitations

1. **Dynamic React DOM Changes:** Travel portals like Ixigo periodically update Tailwind/React class names and promotional iframe popups (`#wiz-iframe-intent`), requiring occasional locator maintenance in `pages/home_page.py` and `pages/flight_page.py`.
2. **Future-Date Dependency:** Dates in `test_data/test_data.csv` must remain in the future relative to the execution date.
3. **Network Dependency:** Live flight search tests require stable internet access and responsive third-party airline search APIs.

---

## 15. Conclusion

This project successfully demonstrates an end-to-end, industry-aligned **Selenium WebDriver + Pytest + Page Object Model** automation framework for Ixigo flight search testing. All 19 automated test checks (`TC01`–`TC15` including CSV-driven One-Way, Round-Trip, and negative validation cases) executed and **passed (`19/19`)**, generating a complete self-contained HTML report (`reports/report.html`) and verified PNG execution screenshots.

---

## 16. Future Enhancements

1. Integrate **Allure Reports** or CI/CD execution via **GitHub Actions**.
2. Add **Python `logging`** to `logs/` for step-level audit trails alongside screenshots.
3. Expand test coverage to **Cabin Class selection** (Economy, Premium Economy, Business) and **Non-Stop / Airline filters** on Ixigo's results page.
4. Support **cross-browser execution** (Firefox and Microsoft Edge) via `driver_factory.py` and `config.json`.
