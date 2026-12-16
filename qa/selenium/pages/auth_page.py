from selenium.webdriver.common.by import By
from .base_page import BasePage


class AuthPage(BasePage):
    CARD_TITLE = (By.CSS_SELECTOR, ".auth-card h2")
    ROLE_BUTTONS = (By.CSS_SELECTOR, ".auth-role-choices button")
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[type='email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[type='password']")
    NAME_INPUT = (By.CSS_SELECTOR, "input[autocomplete='name']")
    SUBMIT_BTN = (By.CSS_SELECTOR, "button.auth-submit")
    NOTICE = (By.CSS_SELECTOR, ".form-notice")
    FORGOT_BTN = (By.CSS_SELECTOR, "button.forgot-link")
    BACK_HOME = (By.CSS_SELECTOR, "a.back-home")

    def select_role(self, label_substring):
        for btn in self.find_all(*self.ROLE_BUTTONS):
            if label_substring.lower() in btn.text.lower():
                btn.click()
                return True
        return False

    def sign_in(self, email, password, role_label="Patient"):
        self.find(*self.CARD_TITLE)
        self.select_role(role_label)
        email_el = self.find(*self.EMAIL_INPUT)
        email_el.clear()
        email_el.send_keys(email)
        pw_el = self.find(*self.PASSWORD_INPUT)
        pw_el.clear()
        pw_el.send_keys(password)
        self.find_clickable(*self.SUBMIT_BTN).click()
