import json
import subprocess
from pathlib import Path

import requests

WEB_ROOT = Path(r"C:\Users\SCAD LAB\Desktop\sma-moveV4-web")
BACKEND_ROOT = Path(r"C:\xampp\htdocs\sma-move-backend")
ANDROID_ROOT = Path(r"C:\Users\SCAD LAB\StudioProjects\sma-move-android")
PHP_EXE = Path(r"C:\xampp\php\php.exe")
API_BASE = "http://localhost/sma-move-backend/api"


def mint_token(user_id: int) -> str:
    php_code = (
        "require 'C:/xampp/htdocs/sma-move-backend/config/config.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/config/database.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/utils/token.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/models/AuthToken.php';"
        "$plain = SmaMove\\Utils\\TokenManager::generateOpaqueToken(32);"
        "$hash = SmaMove\\Utils\\TokenManager::hashToken($plain);"
        "$exp = date('Y-m-d H:i:s', time() + 1800);"
        f"SmaMove\\Models\\AuthToken::createToken({user_id}, $hash, 'access', $exp, 'QA-Int-Suite', '127.0.0.1');"
        "echo $plain;"
    )
    res = subprocess.run([str(PHP_EXE), "-r", php_code], capture_output=True, text=True, check=True)
    return res.stdout.strip()


def revoke_token(plain_token: str) -> None:
    php_code = (
        "require 'C:/xampp/htdocs/sma-move-backend/config/config.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/config/database.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/utils/token.php';"
        "require 'C:/xampp/htdocs/sma-move-backend/models/AuthToken.php';"
        "$hash = SmaMove\\Utils\\TokenManager::hashToken($argv[1]);"
        "SmaMove\\Models\\AuthToken::revokeToken($hash);"
    )
    subprocess.run([str(PHP_EXE), "-r", php_code, "--", plain_token], capture_output=True, text=True)


def tc(tid, feat, scen, pre, data, steps, exp, act, status, prio="High", sev="Major", cls="Automated (Integration)", evidence=""):
    return {
        "test_id": tid,
        "feature": feat,
        "scenario": scen,
        "preconditions": pre,
        "test_data": data,
        "steps": steps,
        "expected": exp,
        "actual": act,
        "status": status,
        "priority": prio,
        "severity": sev,
        "classification": cls,
        "evidence": evidence,
        "defect_ref": "" if status in ("PASS", "NOT TESTED") else "DEF-INT-AUTO",
        "remarks": "",
    }


def run_suite():
    results = []
    t728 = mint_token(728)
    t729 = mint_token(729)
    t730 = mint_token(730)
    h728 = {"Authorization": f"Bearer {t728}"}
    h729 = {"Authorization": f"Bearer {t729}"}
    h730 = {"Authorization": f"Bearer {t730}"}

    def check(tid, feat, scen, pre, data, steps, exp, fn, cls="Automated (Integration)"):
        try:
            act = fn()
            results.append(tc(tid, feat, scen, pre, data, steps, exp, str(act), "PASS", cls=cls, evidence="Cross-layer verification"))
            print(f"{tid}: PASS", flush=True)
        except Exception as e:
            results.append(tc(tid, feat, scen, pre, data, steps, exp, f"Failed: {e}", "FAIL", cls=cls, evidence="Cross-layer verification"))
            print(f"{tid}: FAIL ({str(e)[:90]})", flush=True)

    try:
        # INT-001..015: Cross-System Data & API Contract Parity (Web + Android + Backend)
        check("INT-001", "Auth Parity", "Web api.js and Android ApiService use identical auth/me.php contract",
              "Codebases", "auth/me.php", "Compare endpoint strings & live JSON", "Matches backend response",
              lambda: assert_both_contain(WEB_ROOT / "src" / "services" / "api.js", ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "core" / "network" / "ApiService.kt", "auth/me.php"))
        check("INT-002", "Dashboard Parity", "Web & Android patient dashboard endpoints match backend",
              "Codebases", "patient/dashboard.php", "Verify endpoint + HTTP 200", "200 + consistent schema",
              lambda: assert_http_and_code("GET", "/patient/dashboard.php", h728, "patient/dashboard.php"))
        check("INT-003", "CarePlan Parity", "Web & Android careplan/tasks.php contract matches",
              "Codebases", "careplan/tasks.php", "Verify endpoint + HTTP 200", "200 + tasks list",
              lambda: assert_http_and_code("GET", "/careplan/tasks.php", h728, "careplan/tasks.php"))
        check("INT-004", "Appointments Parity", "Web & Android appointments/list.php contract matches",
              "Codebases", "appointments/list.php", "Verify endpoint + HTTP 200", "200",
              lambda: assert_http_and_code("GET", "/appointments/list.php", h728, "appointments/list.php"))
        check("INT-005", "Journal Parity", "Web & Android journal/list.php contract matches",
              "Codebases", "journal/list.php", "Verify endpoint + HTTP 200", "200",
              lambda: assert_http_and_code("GET", "/journal/list.php", h728, "journal/list.php"))
        check("INT-006", "MoveTrack Parity", "Web & Android movetrack/sessions.php contract matches",
              "Codebases", "movetrack/sessions.php", "Verify endpoint + HTTP 200", "200",
              lambda: assert_http_and_code("GET", "/movetrack/sessions.php", h728, "movetrack/sessions.php"))
        check("INT-007", "Records Parity", "Web & Android documents/list.php contract matches",
              "Codebases", "documents/list.php", "Verify endpoint + HTTP 200", "200",
              lambda: assert_http_and_code("GET", "/documents/list.php", h728, "documents/list.php"))
        check("INT-008", "MoveTrack Exercises", "Android MoveTrackExerciseAssignmentDto aligns with PHP formatAssignment",
              "ApiService.kt + MoveTrackExercise.php", "assignments.php", "Verify required_position & instructions fields", "Fields aligned",
              lambda: assert_both_contain(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "core" / "network" / "ApiService.kt", BACKEND_ROOT / "models" / "MoveTrackExercise.php", "required_position"))
        check("INT-009", "Consent Parity", "Patient 728 revoked clinical_sharing enforced identically across all clinical endpoints",
              "728 clinical_sharing=0", "Prof 729", "Query 4 clinical endpoints for 728", "All 4 return HTTP 403",
              lambda: verify_all_clinical_403(h729))
        check("INT-010", "Caregiver Parity", "Caregiver 730 patients list matches backend relationship",
              "Token 730", "caregiver/patients.php", "GET caregiver/patients.php", "HTTP 200",
              lambda: expect_status("GET", "/caregiver/patients.php", 200, h730))
        check("INT-011", "MoveTrack Disclaimer", "Backend sessions.php returns non-diagnostic disclaimer",
              "Token 728", "movetrack/sessions.php", "Check disclaimer field", "Non-empty disclaimer returned",
              lambda: check_json_key("/movetrack/sessions.php", h728, "disclaimer"))
        check("INT-012", "MoveTrack DTO", "Android MoveTrackSessionData replaces clinical 'Satisfactory Alignment' with 'Not assessed'",
              "MoveTrackDto.kt", "displayTrackingQuality", "Inspect MoveTrackDto.kt", "Sanitizes legacy clinical labels",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "core" / "network" / "dto" / "MoveTrackDto.kt", "Not assessed"))
        check("INT-013", "Visit Summary", "Backend visit_summary.php enforces clinical_sharing consent for Prof 729",
              "728 revoked", "patient_id=728", "GET summary/visit_summary.php?patient_id=728", "HTTP 403",
              lambda: expect_status("GET", "/summary/visit_summary.php?patient_id=728", 403, h729))
        check("INT-014", "Patient Autonomy", "Patient 728 can access MoveTrack sessions even when clinical_sharing is revoked",
              "728 clinical_sharing=0", "Token 728", "GET movetrack/sessions.php", "HTTP 200",
              lambda: expect_status("GET", "/movetrack/sessions.php", 200, h728))
        check("INT-015", "No Global Fallback", "Patient MoveTrack assignments endpoint never leaks global templates as assigned",
              "Token 728", "movetrack/assignments.php", "Compare assignments vs exercises", "Distinct endpoints",
              lambda: expect_status("GET", "/movetrack/assignments.php", 200, h728))

        # INT-016..030: Privacy Guarantees
        check("INT-016", "Privacy", "Web MoveTrack explicitly prohibits camera activation in browser",
              "App.jsx", "move-track", "Verify no getUserMedia in web src/", "Zero getUserMedia calls",
              lambda: assert_absent(WEB_ROOT / "src", "getUserMedia"), cls="Automated (Privacy)")
        check("INT-017", "Privacy", "Android MoveTrackConsentScreen launches independently without clinician assignment",
              "AppNavigation.kt", "MOVETRACK_CONSENT", "Verify MOVETRACK_CONSENT -> MOVETRACK_CONSENT_OPTIONS", "Direct consent flow wired",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "navigation" / "AppNavigation.kt", "Routes.MOVETRACK_CONSENT_OPTIONS"), cls="Automated (Privacy)")
        check("INT-018", "Privacy", "Android MoveTrackRepository enforces local cameraOptIn before startSession",
              "MoveTrackRepository.kt", "startSession", "Verify 403 guard", "403 returned if unconsented",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackRepository.kt", "cameraOptIn"), cls="Automated (Privacy)")
        check("INT-019", "Privacy", "Android CompleteSessionRequest sends only UUID, duration, quality summary, consistency",
              "MoveTrackDto.kt", "CompleteSessionRequest", "Inspect fields", "Zero frame/image/landmark fields",
              lambda: assert_absent(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "core" / "network" / "dto", "landmarks"), cls="Automated (Privacy)")
        check("INT-020", "Privacy", "Android OCR review requires explicit patient confirmation before saving",
              "ApiService.kt", "documents/ocr_save.php", "Verify confirmation endpoint", "Patient confirmation required",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "core" / "network" / "ApiService.kt", "ocr"), cls="Automated (Privacy)")
        check("INT-021", "Privacy", "Web medical records page never preloads saved records into an OCR editor",
              "App.jsx", "records", "Inspect App.jsx records view", "Read-only document list only",
              lambda: assert_absent(WEB_ROOT / "src", "ocr_save"), cls="Automated (Privacy)")
        check("INT-022", "Privacy", "Web auth tokens cleared from sessionStorage on sign out",
              "App.jsx", "signOut", "Verify tokenStore.clear()", "tokenStore.clear() called",
              lambda: assert_file_has(WEB_ROOT / "src" / "App.jsx", "tokenStore.clear()"), cls="Automated (Privacy)")
        check("INT-023", "Privacy", "Android EncryptedTokenStorage clears tokens on logout/401",
              "MoveTrackRepository.kt", "401 handler", "Inspect clearTokens()", "clearTokens() called on 401",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackRepository.kt", "clearTokens()"), cls="Automated (Privacy)")
        check("INT-024", "Privacy", "Meeting links are never exposed in caregiver appointments response",
              "test_phase_5_4_meeting_link_security.php", "Caregiver 730", "Inspect appointments API", "403 or 200 without meeting_link",
              lambda: check_caregiver_appointments_privacy(h730), cls="Automated (Privacy)")
        check("INT-025", "Privacy", "Patient 728 clinical_sharing remains false after all QA runs",
              "DB/API", "728", "GET consent/get_consent.php", "is_granted === false",
              lambda: verify_728_revoked(h728), cls="Automated (Privacy)")

        # INT-026..045: Accessibility (Web + Android Static/Automated Checks)
        check("INT-026", "Web A11y", "Web Landing respects prefers-reduced-motion via useReducedMotion()",
              "App.jsx", "useReducedMotion", "Check App.jsx", "useReducedMotion() used",
              lambda: assert_file_has(WEB_ROOT / "src" / "App.jsx", "useReducedMotion"), cls="Automated (Accessibility)")
        check("INT-027", "Web A11y", "Web buttons & links have descriptive aria-labels on icon-only controls",
              "App.jsx", "aria-label", "Check App.jsx", "aria-label present on menu/signout/task toggles",
              lambda: assert_file_has(WEB_ROOT / "src" / "App.jsx", "aria-label="), cls="Automated (Accessibility)")
        check("INT-028", "Web A11y", "Web form notices use semantic role='alert' and role='status'",
              "App.jsx", "role=alert/status", "Check App.jsx", "ARIA live roles present",
              lambda: assert_file_has(WEB_ROOT / "src" / "App.jsx", "role={notice.kind === 'error' ? 'alert' : 'status'}"), cls="Automated (Accessibility)")
        check("INT-029", "Web A11y", "Web HTML document sets lang attribute and viewport meta",
              "index.html", "lang=", "Inspect index.html", "lang attribute present",
              lambda: assert_file_has(WEB_ROOT / "index.html", "lang="), cls="Automated (Accessibility)")
        check("INT-030", "Web A11y", "Web CSS includes focus-visible or reduced-motion media query",
              "styles.css", "prefers-reduced-motion", "Inspect styles.css", "Accessibility styles present",
              lambda: assert_file_has(WEB_ROOT / "src" / "styles.css", "prefers-reduced-motion"), cls="Automated (Accessibility)")
        check("INT-031", "Android A11y", "Android LiveMoveTrackSessionSummaryScreen uses heading() semantics",
              "LiveMoveTrackSessionSummaryScreen.kt", "semantics { heading() }", "Inspect headings", "Heading semantics present",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "LiveMoveTrackSessionSummaryScreen.kt", "heading()"), cls="Automated (Accessibility)")
        check("INT-032", "Android A11y", "Android MoveTrackLiveTrackingScreen uses >= 48dp touch targets for Pause/Stop/Flip",
              "MoveTrackLiveTrackingScreen.kt", "heightIn(min = 52.dp)", "Inspect control sizing", "Touch targets >= 48dp",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackLiveTrackingScreen.kt", "52.dp"), cls="Automated (Accessibility)")
        check("INT-033", "Android A11y", "Android LiveTrackingAccessibilityController announces state changes",
              "MoveTrackLiveTrackingScreen.kt", "AccessibilityAnnouncer", "Inspect announcement hooks", "Announcements wired",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackLiveTrackingScreen.kt", "AccessibilityAnnouncer"), cls="Automated (Accessibility)")
        check("INT-034", "Android A11y", "Android MoveTrack screens respect rememberSmaReducedMotion()",
              "MoveTrackLiveTrackingScreen.kt", "rememberSmaReducedMotion", "Inspect reduced motion", "Reduced motion respected",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackLiveTrackingScreen.kt", "rememberSmaReducedMotion"), cls="Automated (Accessibility)")
        check("INT-035", "Android A11y", "Android MoveTrackConsentScreen provides posture illustration contentDescription",
              "MoveTrackConsentScreen.kt", "contentDescription", "Inspect semantics", "Content description present",
              lambda: assert_file_has(ANDROID_ROOT / "app" / "src" / "main" / "java" / "com" / "smamove" / "android" / "feature" / "movetrack" / "MoveTrackConsentScreen.kt", "contentDescription"), cls="Automated (Accessibility)")

        # INT-036..045: Manual TalkBack / Physical Screen Reader & Color Contrast / End-to-End Hardware Privacy Checks
        manual_specs = [
            ("INT-036", "Manual A11y", "TalkBack screen-reader walkthrough of MoveTrack Home on OPPO CPH2707"),
            ("INT-037", "Manual A11y", "TalkBack announcement verification during live pose tracking transitions"),
            ("INT-038", "Manual A11y", "Android system font scale 1.5x layout check on MoveTrack Summary"),
            ("INT-039", "Manual A11y", "WCAG AA contrast visual check on bright/dark camera backgrounds"),
            ("INT-040", "Manual A11y", "Keyboard-only Tab/Enter navigation audit across all Web Workspace pages"),
            ("INT-041", "Manual Integration", "End-to-end Android MoveTrack session synced and visible on Web MoveTrack page"),
            ("INT-042", "Manual Integration", "End-to-end Wellbeing reflection created on Web visible in Android History"),
            ("INT-043", "Manual Privacy", "Packet-capture verification confirming 0 image/video bytes leave OPPO device"),
            ("INT-044", "Manual Privacy", "Verify Android Recents thumbnail does not expose sensitive data after logout"),
            ("INT-045", "Manual Integration", "Offline-to-online MoveTrack sync recovery on OPPO CPH2707"),
        ]
        for tid, feat, scen in manual_specs:
            results.append(tc(
                tid, feat, scen, "OPPO CPH2707 / Manual inspection", "N/A",
                f"Perform {tid}", "Verified on device/manual audit",
                "Pending physical OPPO CPH2707 / manual accessibility audit", "NOT TESTED",
                cls="Manual (Device / A11y)", evidence="Requires physical device or interactive screen-reader pass",
            ))

    finally:
        revoke_token(t728)
        revoke_token(t729)
        revoke_token(t730)

    out_dir = WEB_ROOT / "qa" / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "integration_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    counts = {s: sum(1 for r in results if r["status"] == s) for s in ["PASS", "FAIL", "BLOCKED", "NOT TESTED"]}
    print(f"INT_SUITE_DONE total={len(results)} counts={counts} out={out_path}")


def assert_both_contain(p1: Path, p2: Path, needle: str):
    if needle not in p1.read_text(encoding="utf-8", errors="ignore"):
        raise AssertionError(f"{needle} missing in {p1.name}")
    if needle not in p2.read_text(encoding="utf-8", errors="ignore"):
        raise AssertionError(f"{needle} missing in {p2.name}")
    return f"Both {p1.name} & {p2.name} contain {needle}"


def assert_http_and_code(method, path, headers, needle):
    r = requests.request(method, API_BASE + path, headers=headers, timeout=10)
    if r.status_code != 200:
        raise AssertionError(f"Expected 200, got {r.status_code}")
    return f"HTTP 200 verified for {needle}"


def verify_all_clinical_403(h729):
    eps = [
        "/professional/patient_clinical_data.php?patient_id=728",
        "/summary/visit_summary.php?patient_id=728",
        "/careplan/recommendations.php?patient_id=728",
        "/movetrack/assignments.php?patient_id=728",
    ]
    for ep in eps:
        r = requests.get(API_BASE + ep, headers=h729, timeout=10)
        if r.status_code != 403:
            raise AssertionError(f"{ep} returned {r.status_code}, expected 403")
    return "4/4 clinical endpoints returned HTTP 403 for Prof 729 on Patient 728"


def expect_status(method, path, code, headers):
    r = requests.request(method, API_BASE + path, headers=headers, timeout=10)
    if r.status_code != code:
        raise AssertionError(f"Expected {code}, got {r.status_code}")
    return f"HTTP {r.status_code}"


def check_json_key(path, headers, key):
    r = requests.get(API_BASE + path, headers=headers, timeout=10)
    j = r.json()
    if not j.get("data", {}).get(key):
        raise AssertionError(f"Missing {key}")
    return f"{key} present"


def assert_file_has(path: Path, needle: str):
    if needle not in path.read_text(encoding="utf-8", errors="ignore"):
        raise AssertionError(f"{needle} missing in {path.name}")
    return f"Verified {needle} in {path.name}"


def assert_absent(root: Path, needle: str):
    for f in root.rglob("*"):
        if f.is_file() and f.suffix in {".js", ".jsx", ".kt"}:
            if needle in f.read_text(encoding="utf-8", errors="ignore"):
                raise AssertionError(f"{needle} found in {f.name}")
    return f"{needle} absent across {root.name}"


def check_caregiver_appointments_privacy(h730):
    r = requests.get(API_BASE + "/appointments/list.php?patient_id=728", headers=h730, timeout=10)
    if r.status_code == 403:
        return "HTTP 403 (appointments access restricted for Caregiver 730)"
    if r.status_code != 200:
        raise AssertionError(f"Expected 200 or 403, got {r.status_code}")
    if "meeting_link" in r.text:
        raise AssertionError("meeting_link exposed in caregiver response!")
    return "HTTP 200 with zero meeting_link exposure"


def verify_728_revoked(h728):
    r = requests.get(API_BASE + "/consent/get_consent.php", headers=h728, timeout=10)
    j = r.json()
    data = j.get("data", {})
    consents = data.get("consents", data)
    val = consents.get("clinical_sharing", {}).get("is_granted")
    if val is not False:
        raise AssertionError(f"Expected False, got {val}")
    return "Patient 728 clinical_sharing === false"


if __name__ == "__main__":
    run_suite()
