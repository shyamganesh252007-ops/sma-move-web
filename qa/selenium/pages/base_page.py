from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    def __init__(self, driver, base_url="http://127.0.0.1:4173", timeout=6):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self, path="/"):
        self.driver.get(f"{self.base_url}{path}")
        return self

    def find(self, by, locator):
        return self.wait.until(EC.presence_of_element_located((by, locator)))

    def find_clickable(self, by, locator):
        return self.wait.until(EC.element_to_be_clickable((by, locator)))

    def find_all(self, by, locator):
        return self.driver.find_elements(by, locator)

    def current_path(self):
        url = self.driver.current_url
        if "://" in url:
            parts = url.split("://", 1)[1]
            idx = parts.find("/")
            return parts[idx:] if idx >= 0 else "/"
        return url
