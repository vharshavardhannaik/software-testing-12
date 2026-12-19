"""
Selenium WebDriver Factory.

Initializes and configures a Chrome WebDriver instance using settings from
config/config.json (browser name, Chrome options, and timeout settings).
"""

from __future__ import annotations

from typing import Any

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver

from utilities.data_reader import load_config


def create_driver(config: dict[str, Any] | None = None) -> WebDriver:
    """
    Create and configure a Selenium WebDriver instance based on config.json.

    Demonstrates:
    - WebDriver creation with ChromeOptions
    - Browser window maximization
    - Page load and implicit wait configuration
    """
    cfg = config or load_config()
    browser_name = cfg.get("browser", "chrome").lower()
    browser_opts = cfg.get("browser_options", {})
    timeouts = cfg.get("timeouts", {})

    if browser_name != "chrome":
        raise ValueError(
            f"Unsupported browser '{browser_name}' in config.json. Only 'chrome' is supported."
        )

    options = ChromeOptions()

    if browser_opts.get("maximize", True):
        options.add_argument("--start-maximized")

    if browser_opts.get("headless", False):
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    if browser_opts.get("disable_notifications", True):
        options.add_argument("--disable-notifications")

    if browser_opts.get("disable_blink_automation", True):
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

    page_load_strategy = browser_opts.get("page_load_strategy", "normal")
    options.page_load_strategy = page_load_strategy

    # Selenium 4's built-in Selenium Manager resolves the matching ChromeDriver automatically
    driver = webdriver.Chrome(options=options)

    if browser_opts.get("maximize", True):
        try:
            driver.maximize_window()
        except Exception:
            pass

    page_load_timeout = int(timeouts.get("page_load_timeout", 45))
    implicit_wait = int(timeouts.get("implicit_wait", 0))
    driver.set_page_load_timeout(page_load_timeout)
    driver.implicitly_wait(implicit_wait)

    return driver
