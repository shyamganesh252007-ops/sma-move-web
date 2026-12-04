# SMA-Move v4 — three-role authentication integration contract

## What this frontend now does
- Shows a dedicated role selector for Patient, Family & Caregiver, and Healthcare Professional.
- Includes sign-in, account creation, password recovery, validation, password visibility, and loading/error states.
- Sends the selected role with login and registration requests.
- Rejects a successful login response if the server's authoritative role does not match the selected role.
- Uses `credentials: 'include'` so the PHP API can issue an HttpOnly session cookie.
- Does not create fake accounts, store passwords, or claim that demo data is authenticated.

## Required environment variables
Copy `.env.example` to `.env.local` and set the exact URLs after inspecting the existing PHP API. These are deliberately blank because this project must not invent endpoint paths:

```env
VITE_AUTH_LOGIN_URL=https://your-api.example/confirmed-login-endpoint
VITE_AUTH_REGISTER_URL=https://your-api.example/confirmed-registration-endpoint
VITE_AUTH_FORGOT_PASSWORD_URL=https://your-api.example/confirmed-password-reset-endpoint
```

Restart Vite after changing environment variables.

## Request bodies expected by this UI
Login:

```json
{"email":"person@example.com","password":"...","role":"patient","remember":true}
```

Registration:

```json
{"name":"Person Name","email":"person@example.com","password":"...","role":"family"}
```

Password recovery:

```json
{"email":"person@example.com"}
```

The existing PHP backend may use different field names. Adapt the frontend payload only after reviewing the real PHP endpoint and Android Retrofit request DTOs. Do not change the production backend contract by assumption.

## Successful login response expected by the current UI

```json
{
  "success": true,
  "user": {
    "id": "server-user-id",
    "name": "Account name",
    "email": "person@example.com",
    "role": "patient"
  }
}
```

Allowed role values are `patient`, `family`, and `professional`. The backend is authoritative: it must derive the role from the authenticated account, not trust the submitted role as permission. The role submitted by the UI is only the user's requested portal context.

## Security requirements for PHP
- Hash passwords with PHP `password_hash()` and verify with `password_verify()`; never store plaintext passwords.
- Issue a random session identifier in an `HttpOnly`, `Secure`, `SameSite` cookie over HTTPS. Do not return long-lived bearer or refresh tokens to browser JavaScript.
- Rotate session IDs after login and privilege changes; expire and revoke sessions on logout and account changes.
- Validate Origin/CSRF protections for cookie-authenticated state-changing requests.
- Enforce role permissions and caregiver sharing on every protected endpoint. Hiding a button in React is not authorization.
- Healthcare professionals must remain pending until server-side credential verification is complete.
- Caregiver accounts must not see patient information until the patient has explicitly approved the relationship and scope.
- Return generic password-recovery messages to avoid account enumeration.
- Apply rate limiting, audit logging, input validation, and least-privilege database access.
- Configure CORS for the exact web origin and allow credentials only for that origin; never use wildcard origins with credentials.

## Before connecting
Inspect the actual PHP login/register/reset endpoints, `/api/auth/me.php`, logout endpoint, role schema, and the Android Retrofit interfaces/DTOs. Confirm the real request and response formats first. Then adapt the API adapter and test with non-production accounts.

## Important current limitation
The website's authentication UI is implemented, and the configurable fetch flow is ready. Real sign-in will not work until the three exact PHP URLs and matching API contracts are configured. No real authentication or cross-platform sync is claimed by this UI package alone.
