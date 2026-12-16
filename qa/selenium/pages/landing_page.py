from selenium.webdriver.common.by import By
from .base_page import BasePage


class LandingPage(BasePage):
    HERO_TITLE = (By.CSS_SELECTOR, ".hero-copy h1")
    NAV_SIGNIN = (By.CSS_SELECTOR, "a.nav-signin")
    NAV_REGISTER = (By.CSS_SELECTOR, "nav.site-nav a[href='/register']")
    ROLE_CARDS = (By.CSS_SELECTOR, ".role-feature")
    FEATURE_TILES = (By.CSS_SELECTOR, ".feature-tile")
    PRIVACY_POINTS = (By.CSS_SELECTOR, ".privacy-points span")
    FAQ_ITEMS = (By.CSS_SELECTOR, ".faq-list details")
    MOBILE_MENU_BTN = (By.CSS_SELECTOR, "button.mobile-menu-trigger")
    SITE_NAV = (By.CSS_SELECTOR, "nav.site-nav")

    def hero_text(self):
        return self.find(*self.HERO_TITLE).text

    def click_signin(self):
        self.find_clickable(*self.NAV_SIGNIN).click()

    def click_register(self):
        self.find_clickable(*self.NAV_REGISTER).click()
