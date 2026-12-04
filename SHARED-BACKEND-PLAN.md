# SMA-Move shared-backend implementation plan

## Goal
Two frontends (Android and web) must operate on one canonical patient/account/permission state.

## System boundary
- Android: Kotlin + Jetpack Compose; existing Retrofit/OkHttp client.
- Web: React + Vite; browser calls the same HTTPS PHP REST API.
- Backend: existing PHP 8.2 / Apache modular monolith.
- Database: existing MariaDB.
- Node.js: local frontend tooling only, not a replacement backend.

## Example: revoke caregiver access
1. Patient signs in on the website. PHP validates the bearer token and derives patient identity from the session.
2. Website requests the actual caregiver relationship list from the PHP API.
3. Patient chooses “Remove access”. Website sends a revocation request to the verified existing API contract.
4. PHP verifies that the authenticated patient owns the relationship, records revocation and updates the canonical permission state in MariaDB in a transaction.
5. Every patient-data API request checks the current relationship status AND patient `caregiver_sharing` consent. A previously issued caregiver token must not bypass a revoked relationship.
6. Android and web both receive 403/appropriate access-denied response on subsequent caregiver requests. Patient's own access remains unaffected.
7. Both clients refresh their caregiver list and display the revoked state.

A UI-only state change, local storage flag or hiding a caregiver row is not sufficient security.

## Synchronization semantics
- Canonical persistence: server + MariaDB.
- Cross-client consistency: read-after-write via API refresh; optional push updates can improve immediacy later.
- Conflict handling: use server timestamps/versioning or explicit conflict responses for concurrently edited records.
- Authorization: enforce on every API request, not only in React routes or Android screens.
- Privacy: minimum necessary data, HTTPS, server-side audit events for sharing/consent changes, and no camera-frame upload for MoveTrack.

## API discovery checklist (do not invent endpoint names)
- Authentication: login, logout, `/api/auth/me.php`, token expiry behavior.
- Caregiver relationships: list, invite, accept/approve, revoke, permission scopes, patient consent.
- Care plan: list, details, completion toggle, create/update/delete if supported.
- Wellbeing: create/read/update/delete according to existing policy.
- Appointments: list/details and supported create/update/cancel operations.
- Patient dashboard: permitted summary data.
- Clinical summaries: patient-approved export and access checks.
- Avatar/profile: preserve existing shared PHP/MariaDB contract.

## Verification test
Use a dedicated test patient and caregiver, never real patient data:
1. Log in as the patient on Android and web.
2. Update a care-plan item on Android; reload web and verify the server's value.
3. Update a supported item on web; reload Android and verify the same server value.
4. Approve caregiver relationship and sharing consent; verify only permitted data is accessible.
5. Revoke caregiver access on web; attempt the same protected API request from the caregiver's Android session and web session; both must be denied by PHP.
6. Verify the patient can still access their own data.
7. Verify audit history and no unintended changes to unrelated records.
