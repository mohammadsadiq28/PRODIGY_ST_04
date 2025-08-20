import os, pytest, time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.safari.options import Options as SafariOptions

BROWSERSTACK_USERNAME = os.getenv("BROWSERSTACK_USERNAME", "sahilbanakar_13boqX")
BROWSERSTACK_ACCESS_KEY = os.getenv("BROWSERSTACK_ACCESS_KEY", "e5mNs418e5UanDdg8Qiu")

assert BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY, "Set BrowserStack env vars!"


REMOTE_URL = f"https://{BROWSERSTACK_USERNAME}:{BROWSERSTACK_ACCESS_KEY}@hub-cloud.browserstack.com/wd/hub"
BASE_URL = "https://www.saucedemo.com/"

# --- Browser capability matrix ---
BROWSERS = [
    # Windows 11
    {"name": "Chrome_Win11",  "browserName": "Chrome",  "os": "Windows", "osVersion": "11"},
    {"name": "Firefox_Win11", "browserName": "Firefox", "os": "Windows", "osVersion": "11"},
    {"name": "Edge_Win11",    "browserName": "Edge",    "os": "Windows", "osVersion": "11"},
    # macOS
    {"name": "Safari_macOS",  "browserName": "Safari",  "os": "OS X",    "osVersion": "Sonoma"},
]

def _options_for(browser_name: str):
    if browser_name.lower() == "chrome":
        return ChromeOptions()
    if browser_name.lower() == "firefox":
        return FirefoxOptions()
    if browser_name.lower() == "edge":
        return EdgeOptions()
    if browser_name.lower() == "safari":
        return SafariOptions()
    raise ValueError(f"Unknown browser: {browser_name}")

def _new_driver(cap):
    opts = _options_for(cap["browserName"])
    # common BrowserStack options
    bstack_opts = {
        "os": cap["os"],
        "osVersion": cap["osVersion"],
        "buildName": "Task04-CrossBrowser",
        "sessionName": cap["name"],
        "projectName": "Prodigy Task 04",
        "local": "false",
        "debug": "true",
        "networkLogs": "true",
        # "seleniumVersion": "4.20.0",  # optional pin
    }
    # set capabilities
    opts.set_capability("browserVersion", "latest")
    opts.set_capability("bstack:options", bstack_opts)
    driver = webdriver.Remote(command_executor=REMOTE_URL, options=opts)
    driver.set_page_load_timeout(60)
    return driver

def _set_session_status(driver, status, reason):
    # Marks the session pass/fail on BrowserStack dashboard
    driver.execute_script(
        'browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"%s","reason":"%s"}}'
        % (status, reason[:240])
    )

@pytest.fixture(params=BROWSERS, ids=[b["name"] for b in BROWSERS])
def driver(request):
    drv = _new_driver(request.param)
    yield drv
    try:
        drv.quit()
    except Exception:
        pass

def login(driver, username, password):
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, 20)

    wait.until(EC.visibility_of_element_located((By.ID, "user-name"))).send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()

def logout(driver):
    wait = WebDriverWait(driver, 15)
    wait.until(EC.element_to_be_clickable((By.ID, "react-burger-menu-btn"))).click()
    wait.until(EC.element_to_be_clickable((By.ID, "logout_sidebar_link"))).click()

def test_positive_login_and_cart(driver):
    try:
        login(driver, "standard_user", "secret_sauce")
        wait = WebDriverWait(driver, 20)
        # Assert on Products page
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "span.title")))
        assert "Swag Labs" in driver.title

        # Add backpack to cart
        wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, '[data-test="add-to-cart-sauce-labs-backpack"]'))
        ).click()

        # Verify cart badge shows 1
        badge = wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "span.shopping_cart_badge")))
        assert badge.text == "1"

        # Logout
        logout(driver)
        wait.until(EC.visibility_of_element_located((By.ID, "login-button")))
        _set_session_status(driver, "passed", "Login, add-to-cart, and logout succeeded.")
    except Exception as e:
        _set_session_status(driver, "failed", f"Positive flow failed: {e}")
        raise

def test_locked_out_user_shows_error(driver):
    try:
        login(driver, "locked_out_user", "secret_sauce")
        wait = WebDriverWait(driver, 20)
        err = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-test="error"]')))
        assert "locked out" in err.text.lower()
        _set_session_status(driver, "passed", "Locked-out user error shown as expected.")
    except Exception as e:
        _set_session_status(driver, "failed", f"Negative login check failed: {e}")
        raise

