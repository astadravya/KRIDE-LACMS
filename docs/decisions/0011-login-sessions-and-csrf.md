# 0011. Server-side sessions, account lockout and signed CSRF tokens

- **Status:** Proposed (accepted when the owner merges the step 2 PR)
- **Date:** 2026-12-19
- **Decided by:** proposed in step 2, from v1.1 §9–§10

## Context

v1.1 §10 asks for Argon2 hashing, secure session cookies, session expiry,
login throttling and CSRF protection. MFA/SSO can come later (§9).

## Decision

- **Passwords:** Argon2id (argon2-cffi defaults), minimum 12 characters.
- **Sessions:** stored in `user_sessions`; the cookie holds a random token and
  the table holds only its SHA-256 hash. Logout revokes the row. Expiry after
  **30 minutes idle** or **8 hours** from login, both configurable.
  Cookies are `HttpOnly`, `SameSite=Lax`, and `Secure` in production.
- **Throttling:** **5** wrong passwords lock the account for **15 minutes**.
  Unknown usernames take the same time to reject as wrong passwords. The page
  always says only "Invalid username or password".
- **CSRF:** signed double-submit cookie; every POST route depends on
  `require_csrf`, and a test fails if one does not.
- **Headers:** strict Content-Security-Policy, no framing, no caching of pages.
  Bootstrap is served from the app itself, not a CDN, so on-prem works offline.

## Consequences

- Sessions can be listed and revoked centrally (needed later for admin screens).
- Lock policy numbers are open for KRIDE to change (see open questions).

## Alternatives considered

- Signed cookie sessions (Starlette `SessionMiddleware`): cannot be revoked on logout.
- JWT: designed for APIs, not server-rendered pages; revocation is awkward.
