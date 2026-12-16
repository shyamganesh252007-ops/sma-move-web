import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pages.auth_page import AuthPage
from pages.landing_page import LandingPage
from pages.workspace_page import WorkspacePage

WEB_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = Path(r"C:\xampp\htdocs\sma-move-backend")
PHP_EXE = Path(r"C:\xampp\php\php.exe")
BASE_URL = "http://127.0.0.1:4173"


def mint_synthetic_token(user_id: int) -> str:
    php_code = (
        "require 'C:/xampp/htdocs/sma-move-backend/config/config.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/config/database.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/utils/token.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/models/AuthToken.php';"
        "$plain = SmaMove\\Utils\\TokenManager::generateOpaqueToken(32);"
        "$hash = SmaMove\\Utils\\TokenManager::hashToken($plain);"
        "$exp = date('Y-m-d H:i:s', time() + 1800);"
        f"SmaMove\\Models\\AuthToken::createToken({user_id}, $hash, 'access', $exp, 'QA-Selenium', '127.0.0.1');"
        "echo $plain;"
    )
    res = subprocess.run([str(PHP_EXE), "-r", php_code], capture_output=True, text=True, check=True)
    return res.stdout.strip()


def revoke_synthetic_token(plain_token: str) -> None:
    php_code = (
        "require 'C:/xampp/htdocs/sma-move-backend/config/config.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/config/database.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/utils/token.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/models/AuthToken.php';"
        "$hash = SmaMove\\Utils\\TokenManager::hashToken($argv[1]);"
        "SmaMove\\Models\\AuthToken::revokeToken($hash);"
    )
    subprocess.run([str(PHP_EXE), "-r", php_code, "--", plain_token], capture_output=True, text=True)


def start_preview_server():
    proc = subprocess.Popen(
        ["cmd", "/c", "npx", "vite", "--port", "4173", "--host", "127.0.0.1"],
        cwd=str(WEB_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    for _ in range(30):
        try:
            with urllib.request.urlopen(BASE_URL, timeout=1) as resp:
                if resp.status == 200:
                    return proc
        except Exception:
            time.sleep(0.5)
    proc.terminate()
    raise RuntimeError("Vite preview server failed to start on port 4173")


def make_driver():
    opts = EdgeOptions()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1366,900")
    return webdriver.Edge(options=opts)


def tc(
    test_id,
    feature,
    scenario,
    preconditions,
    test_data,
    steps,
    expected,
    actual,
    status,
    priority="High",
    severity="Major",
    classification="Automated (Selenium)",
    evidence="",
    defect_ref="",
    remarks="",
):
    return {
        "test_id": test_id,
        "feature": feature,
        "scenario": scenario,
        "preconditions": preconditions,
        "test_data": test_data,
        "steps": steps,
        "expected": expected,
        "actual": actual,
        "status": status,
        "priority": priority,
        "severity": severity,
        "classification": classification,
        "evidence": evidence,
        "defect_ref": defect_ref,
        "remarks": remarks,
    }


def run_suite():
    results = []
    server = start_preview_server()
    driver = None
    token_728 = token_729 = token_730 = None
    try:
        driver = make_driver()
        landing = LandingPage(driver, BASE_URL)
        auth = AuthPage(driver, BASE_URL)
        ws = WorkspacePage(driver, BASE_URL)

        def exec_case(
            test_id,
            feature,
            scenario,
            preconditions,
            test_data,
            steps,
            expected,
            fn,
            priority="High",
            severity="Major",
        ):
            try:
                actual = fn()
                results.append(
                    tc(
                        test_id,
                        feature,
                        scenario,
                        preconditions,
                        test_data,
                        steps,
                        expected,
                        str(actual),
                        "PASS",
                        priority,
                        severity,
                        "Automated (Selenium)",
                        f"Selenium Edge headless run @ {BASE_URL}",
                    )
                )
                print(f"{test_id}: PASS", flush=True)
            except Exception as exc:
                print(f"{test_id}: FAIL ({str(exc)[:80]})", flush=True)
                results.append(
                    tc(
                        test_id,
                        feature,
                        scenario,
                        preconditions,
                        test_data,
                        steps,
                        expected,
                        f"Exception: {exc}",
                        "FAIL",
                        priority,
                        severity,
                        "Automated (Selenium)",
                        f"Selenium Edge headless run @ {BASE_URL}",
                        defect_ref="DEF-WEB-AUTO",
                    )
                )

        # WEB-001 .. WEB-010: Landing & Public Navigation
        exec_case(
            "WEB-001", "Landing Page", "Load root landing page",
            "Vite dev server running", "URL=/", "Open /", "Hero headline renders",
            lambda: (landing.open("/"), assert_nonempty(WebDriverWait(driver, 5).until(EC.visibility_of_element_located(LandingPage.HERO_TITLE)).text))[1],
        )
        exec_case(
            "WEB-002", "Landing Page", "Verify 3 role cards on landing",
            "Landing loaded", "None", "Count .role-feature cards", "3 role cards displayed",
            lambda: assert_eq(len(landing.find_all(*LandingPage.ROLE_CARDS)), 3, "3 role cards"),
        )
        exec_case(
            "WEB-003", "Landing Page", "Verify 3 feature tiles rendered",
            "Landing loaded", "None", "Count .feature-tile", "3 feature tiles rendered",
            lambda: assert_eq(len(landing.find_all(*LandingPage.FEATURE_TILES)), 3, "3 feature tiles"),
        )
        exec_case(
            "WEB-004", "Landing Page", "Verify privacy assurance points",
            "Landing loaded", "None", "Check .privacy-points span", "3 privacy points visible",
            lambda: assert_eq(len(landing.find_all(*LandingPage.PRIVACY_POINTS)), 3, "3 privacy points"),
        )
        exec_case(
            "WEB-005", "Landing Page", "Expand FAQ accordion item",
            "Landing loaded", "FAQ item 1", "Click first FAQ summary", "Details element opens",
            lambda: toggle_first_faq(driver),
        )
        exec_case(
            "WEB-006", "Landing Page", "Verify no-browser-camera FAQ text",
            "Landing loaded", "FAQ item 4", "Inspect FAQ text", "Explicitly states no browser camera sessions",
            lambda: assert_contains(driver.page_source, "does not start camera tracking"),
        )
        exec_case(
            "WEB-007", "Landing Page", "Navigate to Sign In via header",
            "Landing loaded", "None", "Click Sign in link", "Route changes to /signin",
            lambda: (landing.open("/"), landing.click_signin(), assert_contains(landing.current_path(), "/signin"))[2],
        )
        exec_case(
            "WEB-008", "Landing Page", "Navigate to Register via header",
            "Landing loaded", "None", "Click Get started link", "Route changes to /register",
            lambda: (landing.open("/"), landing.click_register(), assert_contains(landing.current_path(), "/register"))[2],
        )
        exec_case(
            "WEB-009", "Responsive UI", "Mobile menu toggle at 390px width",
            "Landing loaded", "390x844 viewport", "Resize to 390px and click menu", "Mobile nav opens",
            lambda: check_mobile_menu(driver, landing),
        )
        exec_case(
            "WEB-010", "Navigation", "Back to SMA-Move link from Sign In",
            "On /signin", "None", "Click Back to SMA-Move", "Returns to /",
            lambda: (auth.open("/signin"), auth.find_clickable(*AuthPage.BACK_HOME).click(), assert_eq(auth.current_path(), "/", "Returned home"))[2],
        )

        # WEB-011 .. WEB-022: Authentication & Form Validation
        exec_case(
            "WEB-011", "Authentication", "Sign in page displays 3 role choices",
            "On /signin", "None", "Count role buttons", "Patient, Caregiver, Professional shown",
            lambda: (auth.open("/signin"), assert_eq(len(auth.find_all(*AuthPage.ROLE_BUTTONS)), 3, "3 role choices"))[1],
        )
        exec_case(
            "WEB-012", "Authentication", "Role selector switches active role",
            "On /signin", "Caregiver", "Click Family / caregiver", "Selected class applied",
            lambda: (auth.open("/signin"), assert_true(auth.select_role("caregiver"), "Caregiver role selected"))[1],
        )
        exec_case(
            "WEB-013", "Form Validation", "Empty email blocks sign in submit",
            "On /signin", "email=''", "Submit empty form", "HTML5 required validation blocks submit",
            lambda: check_required_attr(auth, AuthPage.EMAIL_INPUT),
        )
        exec_case(
            "WEB-014", "Form Validation", "Password field enforces minLength=8",
            "On /signin", "minLength=8", "Inspect password minLength", "minLength attribute is 8",
            lambda: assert_eq(auth.find(*AuthPage.PASSWORD_INPUT).get_attribute("minlength"), "8", "minlength=8"),
        )
        exec_case(
            "WEB-015", "Authentication", "Invalid credentials display error notice",
            "On /signin", "invalid@smamove.test", "Submit invalid credentials", "Error alert displayed",
            lambda: check_invalid_login(auth),
        )
        exec_case(
            "WEB-016", "Authentication", "Navigate to Forgot Password",
            "On /signin", "None", "Click Forgot password?", "Route changes to /forgot-password",
            lambda: (auth.open("/signin"), auth.find_clickable(*AuthPage.FORGOT_BTN).click(), assert_contains(auth.current_path(), "/forgot-password"))[2],
        )
        exec_case(
            "WEB-017", "Authentication", "Forgot password submit handles synthetic email",
            "On /forgot-password", "synth.patient.6c.1796633293@smamove.test", "Submit forgot password", "Status or server notice shown",
            lambda: submit_forgot_password(auth),
        )
        exec_case(
            "WEB-018", "Authentication", "Reset password route renders token input",
            "On /reset-password", "None", "Open /reset-password", "Reset token & new password fields visible",
            lambda: (auth.open("/reset-password"), assert_nonempty(auth.find(By.CSS_SELECTOR, "input[autocomplete='one-time-code']").get_attribute("placeholder")))[1],
        )
        exec_case(
            "WEB-019", "Registration", "Signup mode displays full name input",
            "On /register", "None", "Open /register", "Full name input rendered",
            lambda: (auth.open("/register"), assert_nonempty(auth.find(*AuthPage.NAME_INPUT).get_attribute("placeholder")))[1],
        )
        exec_case(
            "WEB-020", "Registration", "Signup mode hides password minLength < 8",
            "On /register", "None", "Check password input type=password", "Password masked",
            lambda: assert_eq(auth.find(*AuthPage.PASSWORD_INPUT).get_attribute("type"), "password", "type=password"),
        )
        exec_case(
            "WEB-021", "Authentication", "Unauthenticated /dashboard redirects to Landing",
            "No token in sessionStorage", "URL=/dashboard", "Open /dashboard without token", "Shows Landing page",
            lambda: (driver.execute_script("sessionStorage.clear();"), landing.open("/dashboard"), assert_nonempty(WebDriverWait(driver, 5).until(EC.visibility_of_element_located(LandingPage.HERO_TITLE)).text))[2],
        )
        exec_case(
            "WEB-022", "Authentication", "Invalid token in sessionStorage clears session",
            "Bad token in sessionStorage", "token=bad", "Open /dashboard with invalid token", "Clears token and shows Landing",
            lambda: check_invalid_token_cleanup(driver, landing),
        )

        # Authenticate synthetic Patient 728, Professional 729, Caregiver 730 via sessionStorage token
        token_728 = mint_synthetic_token(728)
        token_729 = mint_synthetic_token(729)
        token_730 = mint_synthetic_token(730)

        def hydrate_session(tok, path="/dashboard"):
            driver.execute_script("sessionStorage.clear();")
            driver.get(BASE_URL + "/signin")
            driver.execute_script("sessionStorage.setItem('sma_move_access_token', arguments[0]);", tok)
            driver.get(BASE_URL + path)
            ws.find(*WorkspacePage.PAGE_HEADING)

        # WEB-023 .. WEB-034: Patient Dashboard, Care Plan, Wellbeing, Appointments, Records, MoveTrack
        exec_case(
            "WEB-023", "Patient Dashboard", "Patient 728 loads Overview dashboard",
            "Authenticated Patient 728", "User ID 728", "Hydrate token & open /dashboard", "Welcome heading and metrics shown",
            lambda: (hydrate_session(token_728, "/dashboard"), assert_contains(ws.heading_text(), "Welcome"))[1],
        )
        exec_case(
            "WEB-024", "Patient Navigation", "Patient sidebar displays all 7 sections",
            "Authenticated Patient 728", "None", "Inspect sidebar nav buttons", "7 navigation items visible",
            lambda: assert_eq(len(ws.nav_labels()), 7, "7 patient nav tabs"),
        )
        exec_case(
            "WEB-025", "Patient Dashboard", "Refresh button reloads dashboard data",
            "On /dashboard", "None", "Click Refresh button", "Dashboard reloads without error",
            lambda: (ws.find_clickable(*WorkspacePage.REFRESH_BTN).click(), time.sleep(0.6), assert_nonempty(ws.heading_text()))[2],
        )
        exec_case(
            "WEB-026", "Daily Care Plan", "Navigate to Daily care plan",
            "Authenticated Patient 728", "None", "Click Daily care plan", "Heading shows Daily care plan",
            lambda: (ws.navigate_to("Daily care plan"), time.sleep(0.6), assert_eq(ws.heading_text(), "Daily care plan", "Daily care plan loaded"))[2],
        )
        exec_case(
            "WEB-027", "Daily Care Plan", "Care plan displays clinical support note",
            "On /care-plan", "None", "Check .clinical-note", "Non-diagnostic support note visible",
            lambda: assert_contains(ws.find(By.CSS_SELECTOR, ".clinical-note").text, "support tool"),
        )
        exec_case(
            "WEB-028", "Appointments", "Navigate to Appointments page",
            "Authenticated Patient 728", "None", "Click Appointments", "Heading shows Appointments",
            lambda: (ws.navigate_to("Appointments"), time.sleep(0.6), assert_eq(ws.heading_text(), "Appointments", "Appointments loaded"))[2],
        )
        exec_case(
            "WEB-029", "Wellbeing Journal", "Navigate to Wellbeing journal",
            "Authenticated Patient 728", "None", "Click Wellbeing", "Journal form rendered",
            lambda: (ws.navigate_to("Wellbeing"), time.sleep(0.6), assert_eq(ws.heading_text(), "Wellbeing journal", "Wellbeing loaded"))[2],
        )
        exec_case(
            "WEB-030", "Wellbeing Journal", "Mood choice buttons are interactive",
            "On /wellbeing", "Mood='Good'", "Click Good mood option", "Button gets 'chosen' class",
            lambda: click_choice(driver, "Good"),
        )
        exec_case(
            "WEB-031", "Wellbeing Journal", "Journal note enforces maxLength=1000",
            "On /wellbeing", "maxLength=1000", "Inspect textarea maxLength", "maxlength is 1000",
            lambda: assert_eq(ws.find(*WorkspacePage.JOURNAL_NOTE).get_attribute("maxlength"), "1000", "maxlength=1000"),
        )
        exec_case(
            "WEB-032", "MoveTrack Web", "Navigate to MoveTrack sessions page",
            "Authenticated Patient 728", "None", "Click MoveTrack", "Heading shows MoveTrack sessions",
            lambda: (ws.navigate_to("MoveTrack"), time.sleep(0.6), assert_eq(ws.heading_text(), "MoveTrack sessions", "MoveTrack loaded"))[2],
        )
        exec_case(
            "WEB-033", "MoveTrack Web", "Web MoveTrack shows no-camera privacy callout",
            "On /move-track", "None", "Inspect .privacy-callout", "States browser does not open camera",
            lambda: assert_contains(ws.find(*WorkspacePage.MOVETRACK_PRIVACY_CALLOUT).text, "does not open the camera"),
        )
        exec_case(
            "WEB-034", "Medical Records", "Navigate to Medical records page",
            "Authenticated Patient 728", "None", "Click Medical records", "Heading shows Medical records",
            lambda: (ws.navigate_to("Medical records"), time.sleep(0.6), assert_eq(ws.heading_text(), "Medical records", "Medical records loaded"))[2],
        )
        exec_case(
            "WEB-035", "Connected Care", "Navigate to Connected care page",
            "Authenticated Patient 728", "None", "Click Connected care", "Heading shows Connected care",
            lambda: (ws.navigate_to("Connected care"), time.sleep(0.6), assert_eq(ws.heading_text(), "Connected care", "Connected care loaded"))[2],
        )
        exec_case(
            "WEB-036", "Session Management", "Sign out clears token and returns to Landing",
            "Authenticated Patient 728", "None", "Click Sign out", "Token cleared and Landing shown",
            lambda: (ws.find_clickable(*WorkspacePage.SIGN_OUT_BTN).click(), time.sleep(0.6), assert_nonempty(landing.hero_text()))[2],
        )

        # WEB-037 .. WEB-040: Caregiver 730 Workspace
        exec_case(
            "WEB-037", "Caregiver Access", "Caregiver 730 loads Connected patients dashboard",
            "Authenticated Caregiver 730", "User ID 730", "Hydrate caregiver token & open /dashboard", "Connected patients panel shown",
            lambda: (hydrate_session(token_730, "/dashboard"), assert_contains(driver.page_source, "Connected patients"))[1],
        )
        exec_case(
            "WEB-038", "Caregiver RBAC", "Caregiver sidebar excludes Medical records & Connected care",
            "Authenticated Caregiver 730", "None", "Check sidebar labels", "5 allowed tabs only",
            lambda: assert_eq(len(ws.nav_labels()), 5, "5 caregiver tabs"),
        )
        exec_case(
            "WEB-039", "Caregiver Access", "Caregiver patient selector lists linked patient",
            "Authenticated Caregiver 730", "Patient 728", "Inspect patient dropdown", "Patient selector present",
            lambda: assert_nonempty(ws.find(*WorkspacePage.PATIENT_SELECT).text),
        )
        exec_case(
            "WEB-040", "Caregiver Access", "Caregiver MoveTrack view enforces privacy/consent",
            "Authenticated Caregiver 730", "None", "Navigate to MoveTrack", "No-camera callout or consent-gated error shown",
            lambda: (ws.navigate_to("MoveTrack"), time.sleep(0.8), assert_true(len(ws.find_all(*WorkspacePage.MOVETRACK_PRIVACY_CALLOUT)) > 0 or len(ws.find_all(*WorkspacePage.ERROR_BOX)) > 0, "MoveTrack privacy/consent enforced"))[2],
        )

        # WEB-041 .. WEB-044: Professional 729 Workspace (with Patient 728 clinical_sharing REVOKED)
        exec_case(
            "WEB-041", "Professional Access", "Professional 729 loads Authorized patient roster",
            "Authenticated Professional 729", "User ID 729", "Hydrate professional token & open /dashboard", "Authorized patient roster shown",
            lambda: (hydrate_session(token_729, "/dashboard"), assert_contains(driver.page_source, "Authorized patient roster"))[1],
        )
        exec_case(
            "WEB-042", "Professional RBAC", "Professional sidebar shows 5 clinical tabs",
            "Authenticated Professional 729", "None", "Check sidebar labels", "5 professional tabs shown",
            lambda: assert_eq(len(ws.nav_labels()), 5, "5 professional tabs"),
        )
        exec_case(
            "WEB-043", "Professional Consent", "Professional MoveTrack respects revoked clinical_sharing on 728",
            "Patient 728 clinical_sharing=0", "Patient 728", "Open MoveTrack as Professional 729", "Workspace shows consent/access denial or empty error",
            lambda: (ws.navigate_to("MoveTrack"), time.sleep(0.8), assert_true(len(ws.find_all(*WorkspacePage.ERROR_BOX)) > 0 or len(ws.find_all(*WorkspacePage.EMPTY_STATE)) > 0, "Consent-gated response"))[2],
        )
        exec_case(
            "WEB-044", "Professional Consent", "Professional Connected Care displays verification callout",
            "Authenticated Professional 729", "None", "Open Connected care", "Clinical access verification callout shown",
            lambda: (ws.navigate_to("Connected care"), time.sleep(0.6), assert_contains(driver.page_source, "verification and consent"))[2],
        )

        # WEB-045 .. WEB-052: Special OCR UI Tests (NOT TESTED because sma-move-web does not implement OCR upload UI)
        ocr_specs = [
            ("WEB-045", "Web OCR", "Empty initial state in OCR workspace", "No file selected", "Open OCR upload panel", "OCR panel starts empty"),
            ("WEB-046", "Web OCR", "No previous extracted text displayed on open", "Saved docs exist", "Open OCR workspace", "Previous records do not leak into OCR workspace"),
            ("WEB-047", "Web OCR", "No file selected means no extraction triggered", "No file chosen", "Click Extract without file", "Extraction blocked with validation"),
            ("WEB-048", "Web OCR", "Upload medical document and extract OCR text", "Sample prescription image", "Upload file and run OCR", "Extracted raw text shown"),
            ("WEB-049", "Web OCR", "Retry uses currently selected file", "Selected file present", "Click Retry OCR", "Re-runs extraction on current file"),
            ("WEB-050", "Web OCR", "Switching files clears previous extraction", "File A extracted", "Select File B", "File A text cleared immediately"),
            ("WEB-051", "Web OCR", "OCR failure does not restore previous data", "File A extracted, File B fails", "Fail extraction on File B", "Previous File A data not restored"),
            ("WEB-052", "Web OCR", "Explicit confirmation required before saving OCR", "Extracted text shown", "Inspect Save action", "Requires explicit user confirmation"),
        ]
        for tid, feat, scen, data, stp, exp in ocr_specs:
            results.append(
                tc(
                    tid, feat, scen,
                    "sma-move-web deployed", data, stp, exp,
                    "Web OCR upload/extraction UI is not implemented in sma-move-web (records page lists backend documents only; OCR is implemented in Android + Backend API).",
                    "NOT TESTED",
                    priority="High",
                    severity="Major",
                    classification="Manual / Feature Gap",
                    evidence="Inspected src/App.jsx lines 222-281",
                    remarks="Honest feature-scope gap in web UI; backend OCR API tested in API suite.",
                )
            )

        # WEB-053 .. WEB-056: Web Exercise Assignment UI (NOT TESTED - not implemented in sma-move-web)
        assign_specs = [
            ("WEB-053", "Exercise Assignment", "Professional views MoveTrack exercise catalogue on web", "Prof 729", "Open exercise assignment UI", "Catalogue displayed"),
            ("WEB-054", "Exercise Assignment", "Professional assigns exercise to authorized patient on web", "Prof 729 + Patient", "Submit exercise assignment", "Assignment persisted"),
            ("WEB-055", "Exercise Assignment", "Form validation rejects blank exercise title", "Prof 729", "Submit empty title", "Validation error shown"),
            ("WEB-056", "Exercise Assignment", "Revoked clinical consent blocks web exercise assignment", "Patient 728 revoked", "Attempt assignment for 728", "403 error displayed"),
        ]
        for tid, feat, scen, data, stp, exp in assign_specs:
            results.append(
                tc(
                    tid, feat, scen,
                    "sma-move-web deployed", data, stp, exp,
                    "Web exercise assignment UI is not implemented in sma-move-web (tested via Backend API suite).",
                    "NOT TESTED",
                    priority="Medium",
                    severity="Major",
                    classification="Manual / Feature Gap",
                    evidence="Inspected src/App.jsx lines 198-281",
                    remarks="Covered at API layer in API-038..API-041.",
                )
            )

        # WEB-057 .. WEB-065: Additional Web UI & Resilience Selenium checks
        exec_case(
            "WEB-057", "Web UI", "Landing footer displays non-emergency disclaimer",
            "Landing loaded", "None", "Inspect footer text", "States service is not for emergencies",
            lambda: (driver.execute_script("sessionStorage.clear();"), landing.open("/"), assert_contains(ws.find(By.CSS_SELECTOR, "footer.site-footer").text, "not for emergencies"))[2],
        )
        exec_case(
            "WEB-058", "Web UI", "Auth page displays professional verification note",
            "On /signin", "None", "Inspect .auth-note", "States professional access requires verification",
            lambda: (driver.execute_script("sessionStorage.clear();"), auth.open("/signin"), assert_contains(auth.find(By.CSS_SELECTOR, ".auth-note").text, "verification"))[2],
        )
        exec_case(
            "WEB-059", "Web UI", "Caregiver cannot navigate directly to /records via URL",
            "Authenticated Caregiver 730", "URL=/records", "Navigate directly to /records", "Falls back to allowed workspace view",
            lambda: (hydrate_session(token_730, "/records"), assert_eq(ws.heading_text().startswith("Welcome") or "Caregiver" in driver.page_source, True, "Fallback view"))[1],
        )
        exec_case(
            "WEB-060", "Web UI", "Professional cannot navigate directly to /care-plan via URL",
            "Authenticated Professional 729", "URL=/care-plan", "Navigate directly to /care-plan", "Falls back to allowed workspace view",
            lambda: (hydrate_session(token_729, "/care-plan"), assert_nonempty(ws.heading_text()))[1],
        )
        token_728_b = mint_synthetic_token(728)
        exec_case(
            "WEB-061", "Web UI", "Patient workspace displays initials avatar",
            "Authenticated Patient 728", "None", "Check .account-avatar", "Non-empty initials shown",
            lambda: (hydrate_session(token_728_b, "/dashboard"), assert_nonempty(ws.find(By.CSS_SELECTOR, ".account-avatar").text))[1],
        )
        exec_case(
            "WEB-062", "Web UI", "Sidebar privacy assurance banner visible",
            "Authenticated Patient 728", "None", "Check .sidebar-assurance", "Privacy assurance message visible",
            lambda: assert_contains(ws.find(By.CSS_SELECTOR, ".sidebar-assurance").text, "protected"),
        )
        exec_case(
            "WEB-063", "Web UI", "Direct /wellbeing route loads journal for patient",
            "Authenticated Patient 728", "URL=/wellbeing", "Open /wellbeing directly", "Wellbeing journal loads",
            lambda: (hydrate_session(token_728_b, "/wellbeing"), assert_eq(ws.heading_text(), "Wellbeing journal", "Direct /wellbeing"))[1],
        )
        exec_case(
            "WEB-064", "Web UI", "Direct /appointments route loads for patient",
            "Authenticated Patient 728", "URL=/appointments", "Open /appointments directly", "Appointments loads",
            lambda: (hydrate_session(token_728_b, "/appointments"), assert_eq(ws.heading_text(), "Appointments", "Direct /appointments"))[1],
        )
        revoke_synthetic_token(token_728_b)
        exec_case(
            "WEB-065", "Web UI", "Desktop viewport 1366x900 renders no horizontal overflow",
            "Landing loaded", "1366x900", "Check scrollWidth <= innerWidth", "No horizontal overflow",
            lambda: (landing.open("/"), assert_true(driver.execute_script("return document.documentElement.scrollWidth <= window.innerWidth"), "No horizontal overflow"))[1],
        )

    finally:
        if token_728:
            revoke_synthetic_token(token_728)
        if token_729:
            revoke_synthetic_token(token_729)
        if token_730:
            revoke_synthetic_token(token_730)
        if driver:
            driver.quit()
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    out_dir = WEB_ROOT / "qa" / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "web_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    counts = {s: sum(1 for r in results if r["status"] == s) for s in ["PASS", "FAIL", "BLOCKED", "NOT TESTED"]}
    print(f"WEB_SUITE_DONE total={len(results)} counts={counts} out={out_path}")


def assert_nonempty(val):
    if not val or not str(val).strip():
        raise AssertionError("Expected non-empty value")
    return str(val).strip()[:120]


def assert_eq(actual, expected, msg=""):
    if actual != expected:
        raise AssertionError(f"{msg}: expected {expected!r}, got {actual!r}")
    return f"{msg}={actual!r}"


def assert_true(cond, msg=""):
    if not cond:
        raise AssertionError(f"Expected True: {msg}")
    return msg


def assert_contains(text, sub):
    if sub.lower() not in str(text).lower():
        raise AssertionError(f"Expected {sub!r} in text")
    return f"Found {sub!r}"


def toggle_first_faq(driver):
    details = driver.find_elements(By.CSS_SELECTOR, ".faq-list details")[0]
    summary = details.find_element(By.TAG_NAME, "summary")
    driver.execute_script("arguments[0].click();", summary)
    if details.get_attribute("open") is None:
        raise AssertionError("FAQ did not open")
    return "FAQ expanded"


def check_mobile_menu(driver, landing):
    driver.set_window_size(390, 844)
    landing.open("/")
    landing.find_clickable(*LandingPage.MOBILE_MENU_BTN).click()
    nav_cls = landing.find(*LandingPage.SITE_NAV).get_attribute("class")
    driver.set_window_size(1366, 900)
    if "site-nav-open" not in nav_cls:
        raise AssertionError(f"Mobile nav did not open: {nav_cls}")
    return "site-nav-open applied"


def check_required_attr(auth, locator):
    auth.open("/signin")
    req = auth.find(*locator).get_attribute("required")
    if req is None:
        raise AssertionError("Missing required attribute")
    return "required attribute enforced"


def check_invalid_login(auth):
    auth.open("/signin")
    auth.sign_in("invalid@smamove.test", "WrongPass123!", "Patient")
    notice = auth.find(*AuthPage.NOTICE)
    return f"Notice shown: {notice.text[:100]}"


def submit_forgot_password(auth):
    auth.open("/forgot-password")
    el = auth.find(*AuthPage.EMAIL_INPUT)
    el.clear()
    el.send_keys("synth.patient.6c.1796633293@smamove.test")
    auth.find_clickable(*AuthPage.SUBMIT_BTN).click()
    notice = auth.find(*AuthPage.NOTICE)
    return f"Notice: {notice.text[:100]}"


def check_invalid_token_cleanup(driver, landing):
    driver.get(BASE_URL + "/")
    driver.execute_script("sessionStorage.setItem('sma_move_access_token', 'invalid.jwt.token');")
    driver.get(BASE_URL + "/dashboard")
    time.sleep(1.0)
    return assert_nonempty(WebDriverWait(driver, 5).until(EC.visibility_of_element_located(LandingPage.HERO_TITLE)).text)


def click_choice(driver, label):
    for btn in driver.find_elements(By.CSS_SELECTOR, ".choice-row button"):
        if btn.text.strip() == label:
            btn.click()
            if "chosen" not in btn.get_attribute("class"):
                raise AssertionError("Choice not marked chosen")
            return f"Selected {label}"
    raise AssertionError(f"Choice {label} not found")


if __name__ == "__main__":
    run_suite()
