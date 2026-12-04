# SMA-Move Web

SMA-Move is a React + Vite web client for the existing SMA-Move PHP API. It is designed for patients, caregivers and healthcare professionals using the same backend and database as the Android app.

## Local development

```powershell
npm install
Copy-Item .env.example .env.local
# Edit .env.local and set VITE_API_BASE_URL to the existing backend's /api directory.
npm run dev
```

For the supplied XAMPP setup, the expected URL pattern is `http://localhost/sma-move-backend/api`. Confirm Apache serves the existing backend at that path. The configured PHP CORS allowlist must include the Vite origin shown by the dev server (usually `http://localhost:5173`). Restart Vite after changing environment variables.

## Backend integration

The web client uses the PHP API's `{ success, message, data }` response envelope and Bearer access token. It uses the verified `auth/login.php`, `auth/signup.php`, `auth/me.php`, `auth/logout.php`, `auth/forgot_password.php`, `careplan/tasks.php`, `careplan/toggle_task.php`, `appointments/list.php`, `journal/list.php`, `journal/create.php`, `movetrack/sessions.php`, `documents/list.php`, and role-specific connected-care endpoints.

The access token is kept in tab-scoped `sessionStorage` so a page refresh can restore the backend session without persisting it in `localStorage`. The backend does not currently expose a web HttpOnly-cookie or token-refresh flow; logout revokes the active access token. Browser storage remains accessible to same-origin JavaScript, so production deployment should use a hardened, same-origin session proxy if the backend is extended to support one.

Backend roles are `patient`, `caregiver`, and `professional`; no frontend role choice grants authorization. PHP remains responsible for verification, relationship approval, consent and granular access checks. The web client does not generate patient records, camera sessions, or local-only success states.

## Implemented screens

- Public, responsive product website with care, privacy and role explanations.
- Backend-backed sign in, registration, password recovery and session restoration.
- Authenticated workspace shell with patient care task reads and completion updates, plus appointment, journal, MoveTrack, medical record and connected-care reads where supported by the existing API.
- Patient wellbeing note submission through the existing journal create endpoint.
- Loading, empty, retry and API error states.

Some existing PHP endpoints require a `patient_id` for caregiver or professional views. The UI surfaces the backend authorization response when a patient context or permission is missing. Professional recommendation workflows and browser camera sessions are not implemented because their supported API contracts are not available for this client.

## Build

```powershell
npm run build
npm run preview
```
