from selenium.webdriver.common.by import By
from .base_page import BasePage


class WorkspacePage(BasePage):
    SIDEBAR_NAV_BTNS = (By.CSS_SELECTOR, ".workspace-nav button")
    PAGE_HEADING = (By.CSS_SELECTOR, ".page-heading h1")
    REFRESH_BTN = (By.CSS_SELECTOR, "button.refresh-button")
    SIGN_OUT_BTN = (By.CSS_SELECTOR, "button[aria-label='Sign out']")
    PATIENT_SELECT = (By.CSS_SELECTOR, "select[aria-label='Select a connected patient']")
    TASK_TOGGLES = (By.CSS_SELECTOR, "button.task-toggle")
    JOURNAL_NOTE = (By.ID, "journal-note")
    JOURNAL_SUBMIT = (By.CSS_SELECTOR, "form.journal-form button.button")
    MOVETRACK_PRIVACY_CALLOUT = (By.CSS_SELECTOR, ".privacy-callout")
    EMPTY_STATE = (By.CSS_SELECTOR, ".empty-state")
    ERROR_BOX = (By.CSS_SELECTOR, ".workspace-error")
    FEEDBACK_BOX = (By.CSS_SELECTOR, ".workspace-feedback")

    def nav_labels(self):
        return [btn.text.strip() for btn in self.find_all(*self.SIDEBAR_NAV_BTNS)]

    def navigate_to(self, label_substring):
        for btn in self.find_all(*self.SIDEBAR_NAV_BTNS):
            if label_substring.lower() in btn.text.lower():
                btn.click()
                return True
        return False

    def heading_text(self):
        return self.find(*self.PAGE_HEADING).text
