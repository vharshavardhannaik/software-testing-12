# software-testing-12

## Ixigo Website Automation Testing Using Selenium WebDriver

A complete college mini-project automating the **Ixigo** (`https://www.ixigo.com/`) flight search workflow using **Python 3**, **Selenium WebDriver**, **Pytest**, **pytest-html**, **Pandas**, and the **Page Object Model (POM)**.

> **Safety Notice:** This project performs strictly **non-destructive testing**. It never completes flight bookings, personal passenger submissions, or payments, and does not bypass CAPTCHAs or website security controls.

---

## Folder Structure

```text
Ixigo_Automation/
├── config/config.json                # External URL (ixigo.com), browser, options, and timeouts
├── test_data/test_data.csv           # External CSV inputs for valid & invalid test cases
├── pages/
│   ├── home_page.py                  # HomePage Page Object (Ixigo flight search widget)
│   └── flight_page.py                # FlightResultsPage Page Object (Ixigo search results)
├── tests/
│   ├── test_homepage.py              # TC01 - TC05, TC15
│   ├── test_flight_search.py         # TC06 - TC12, TC14 + CSV parameterized E2E
│   └── test_validation.py            # TC13 negative input tests
├── utilities/
│   ├── driver_factory.py             # Chrome WebDriver factory
│   ├── data_reader.py                # JSON config & Pandas CSV reader
│   └── screenshot.py                 # PNG screenshot capture helper
├── reports/                          # Generated HTML report (report.html)
├── screenshots/                      # Captured execution & failure screenshots
├── documentation/
│   ├── project_report.md             # Full 16-section college mini-project report
│   ├── test_cases.md                 # TC01 - TC15 test case specification table
│   └── test_execution_results.md     # Verified 19/19 passing run results
├── conftest.py                       # Fixtures, failure screenshots, pytest-html hooks
├── pytest.ini                        # Pytest defaults & custom markers
└── requirements.txt                  # Python dependencies
```

---

## Installation (Windows)

Open **PowerShell** inside `c:\stem\Ixigo_Automation` and install dependencies:

```powershell
pip install -r requirements.txt
```

> **Note:** Selenium 4 includes **Selenium Manager**, which automatically downloads and caches the matching `chromedriver.exe` for your installed Google Chrome browser.

---

## Configuration & External Test Data

- **Configuration (`config/config.json`):** Edit `base_url`, `browser_options` (`maximize`, `headless`, `disable_notifications`), and `timeouts` (`explicit_wait`, `page_load_timeout`, `short_wait`) without touching Python files.
- **Test Data (`test_data/test_data.csv`):** Edit or add rows with columns:
  `test_case_id,source_city,destination_city,departure_date,return_date,traveller_count,expected_result`
  *(Ensure `departure_date` and `return_date` use `YYYY-MM-DD` and are future dates relative to the test execution date.)*

---

## Execution Commands (Windows)

Run all tests with verbose output and generate the HTML report:

```powershell
cd c:\stem\Ixigo_Automation
python -m pytest -v --html=reports/report.html --self-contained-html
```

Run individual test suites by marker or file:

```powershell
python -m pytest tests/test_homepage.py -v
python -m pytest tests/test_flight_search.py -v
python -m pytest tests/test_validation.py -v
```

> **Tip:** If `pytest` is on your Windows `PATH`, `pytest -v` works directly; otherwise use `python -m pytest -v`.

---

## Opening the HTML Report

After execution completes, open `reports/report.html` in Google Chrome or Microsoft Edge:

```powershell
Start-Process "reports\report.html"
```

The report includes:
- Project title (`Ixigo Flight Search Automation`) and environment metadata
- Custom columns: **Test Case ID**, **Description**, **Expected Result**, **Actual Result**
- **PASS / FAIL** status badges
- Embedded PNG screenshots

---

## How to Demonstrate to College Faculty

1. **Explain the Architecture:** Show the folder layout (`config/`, `test_data/`, `pages/`, `tests/`, `utilities/`, `reports/`, `screenshots/`, `documentation/`).
2. **Demonstrate Zero Hardcoding:** Open `config/config.json` and `test_data/test_data.csv` to show that URLs, wait timeouts, cities, dates, and traveller counts are driven externally via `utilities/data_reader.py`.
3. **Walk Through POM & Selenium Concepts:** Show `pages/home_page.py` (`WebDriverWait`, `ExpectedConditions`, iframe popup handling, `find_elements`, `click`, `send_keys`, exception handling) and `conftest.py` (fixtures, `driver.quit()`, automatic screenshot on failure, `pytest-html` hooks).
4. **Run the Tests Live:** Execute `python -m pytest -v --html=reports/report.html --self-contained-html` in PowerShell so faculty can watch Chrome launch, search One-Way and Round-Trip flights on Ixigo, validate negative inputs, capture screenshots, and pass all 19 checks.
5. **Present Report & Documentation:** Open `reports/report.html` in a browser and walk through `documentation/project_report.md` and `documentation/test_execution_results.md`.
