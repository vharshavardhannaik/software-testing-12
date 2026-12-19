# Test Case Specification — Ixigo Flight Search Automation

## 1. Functional & Reporting Test Cases (TC01 – TC15)

| Test Case ID | Test Scenario | Pre-Conditions | Test Steps | Test Data | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC01** | Verify Ixigo website opens successfully | Chrome installed, network available | 1. Launch Chrome via `create_driver()`.<br>2. Navigate to `base_url`.<br>3. Verify URL and absence of block/error pages. | `config.json`: `https://www.ixigo.com/` | Website loads cleanly with `ixigo.com` in URL and no security/network error. |
| **TC02** | Verify homepage title is correct | Ixigo homepage loaded | 1. Read `driver.title`.<br>2. Verify title is not an error page and matches expected keywords. | `config.json`: `["ixigo", "Flight"]` | Page title contains the configured Ixigo keywords. |
| **TC03** | Verify Flights section is accessible | Homepage loaded, popups closed | 1. Locate `//a[contains(@href,'/flights')]`.<br>2. Verify displayed and enabled. | N/A | Flights tab is visible and enabled. |
| **TC04** | Verify From city field is available | Homepage loaded | 1. Wait for From field visibility.<br>2. Check `is_displayed()` and `is_enabled()`. | N/A | From city field is visible and enabled. |
| **TC05** | Verify To city field is available | Homepage loaded | 1. Wait for To field visibility (`//span[normalize-space()='To']/ancestor::div[3]`).<br>2. Check `is_displayed()` and `is_enabled()`. | N/A | To city field is visible and enabled. |
| **TC06** | Enter source & destination cities from CSV | Homepage flight widget ready | 1. Open From input, type `source_city`, click matching suggestion.<br>2. Open To input, type `destination_city`, click matching suggestion. | `test_data.csv` (`TC_SEARCH_01`, `TC_SEARCH_02`) | Selected `originId` and `destinationId` reflect the CSV cities/airport codes. |
| **TC07** | Select departure date from CSV | Source & destination entered | 1. Convert `YYYY-MM-DD` to `Month Day, Year`.<br>2. Navigate calendar months and click date button. | `test_data.csv`: `departure_date` | Departure date cell is selected on the calendar. |
| **TC08** | Select return date if required | Departure date selected | 1. Check if `return_date` is non-empty.<br>2. If present (Round Trip), select return date; else skip. | `test_data.csv`: `return_date` | Return date selected for round-trip rows; skipped for one-way rows. |
| **TC09** | Select number of travellers | Dates selected | 1. Close calendar if open and click `Travellers & Class`.<br>2. Select adult count button and click `Done`. | `test_data.csv`: `traveller_count` | Specified adult count is applied to the search widget. |
| **TC10** | Click Search button | All search fields populated | 1. Click `//button[normalize-space()='Search']`. | N/A | Query submits and browser initiates navigation to flight results. |
| **TC11** | Verify flight search results displayed | Search submitted | 1. Wait for `search/result/flight` in URL.<br>2. Wait for visible `Book` buttons / pricing cards. | N/A | At least one flight result card is displayed. |
| **TC12** | Verify source & destination match results | Results page loaded | 1. Inspect results `originId`, `destinationId`, and URL query params.<br>2. Match against input cities/codes. | `test_data.csv` | Source and destination on results page match CSV input data. |
| **TC13** | Verify invalid/missing input handling | Homepage loaded | 1. Run negative CSV rows (same city, missing destination, invalid city).<br>2. Assert error or prevention of navigation. | `test_data.csv` (`TC_INVALID_01`–`03`) | Invalid/missing input is rejected cleanly without navigating to results. |
| **TC14** | Capture screenshots of test execution | Active WebDriver session | 1. Call `capture_screenshot()` during execution and on failure via `conftest.py`. | N/A | Timestamped `.png` files saved in `screenshots/`. |
| **TC15** | Generate final test execution report | Pytest suite executed with `pytest-html` | 1. Execute `pytest --html=reports/report.html --self-contained-html`.<br>2. Verify plugin & report file. | `pytest.ini` | Self-contained `reports/report.html` generated with custom test columns and screenshots. |

---

## 2. External Test Data (`test_data/test_data.csv`)

| `test_case_id` | `source_city` | `destination_city` | `departure_date` | `return_date` | `traveller_count` | `expected_result` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TC_SEARCH_01` | `Delhi` | `Mumbai` | `2027-01-15` | *(empty)* | `1` | `PASS` |
| `TC_SEARCH_02` | `Bengaluru` | `Hyderabad` | `2027-01-20` | `2027-01-25` | `2` | `PASS` |
| `TC_INVALID_01` | `Delhi` | `Delhi` | `2027-01-15` | *(empty)* | `1` | `ERROR_SAME_CITY` |
| `TC_INVALID_02` | `Mumbai` | *(empty)* | `2027-01-15` | *(empty)* | `1` | `ERROR_MISSING_INPUT` |
| `TC_INVALID_03` | `XyzInvalidCity123` | `Mumbai` | `2027-01-15` | *(empty)* | `1` | `ERROR_INVALID_CITY` |
