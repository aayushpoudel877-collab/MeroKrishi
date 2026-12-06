# Authentication and authorization

## Endpoints

All routes are under `/api/v1`.

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | /auth/register | Public | Create a farmer account |
| POST | /auth/login | Public | Verify credentials and issue an access token |
| POST | /auth/logout | Bearer token | Revoke the current token |
| GET | /auth/me | Bearer token | Return the current account's safe profile |
| GET | /admin/access-check | Admin bearer token | Verify administrator-only access |

## Registration

Send JSON with `full_name`, `email` and `password` to `POST /api/v1/auth/register`.

- Names are trimmed and repeated whitespace is normalized.
- Email is validated and stored in lowercase.
- Passwords must contain 12–128 characters.
- Passwords are hashed with Argon2; plaintext passwords are never stored or returned.
- The public registration endpoint always creates a `farmer`. A client-supplied `role` field is ignored and cannot create an administrator.
- Duplicate email addresses return HTTP 409.

Example request:

```json
{
  "full_name": "Example Farmer",
  "email": "farmer@example.com",
  "password": "replace-this-with-a-long-unique-password"
}
```

## Login and token use

Send `email` and `password` to `POST /api/v1/auth/login`. A successful response includes `access_token`, `token_type` and `expires_in` (seconds). Send the token on protected requests:

```
Authorization: Bearer <access_token>
```

Tokens are signed using HS256 and expire after 30 minutes by default. The API checks the signature, issuer, expiry, token type, current database account and active status on each protected request. Role authorization reads the user's current database role rather than trusting a role claim supplied by the token.

## Configuration

Set these variables in the deployment environment:

- `MEROKRISHI_JWT_SECRET`: random secret of at least 32 bytes. Authentication fails closed if this variable is missing or too short. Copy the root `.env.example` to `.env` for local development; python-dotenv loads that file. Never reuse the example value in a deployment.
- `MEROKRISHI_ACCESS_TOKEN_MINUTES`: token lifetime from 1 to 1440 minutes (default 30).
- `MEROKRISHI_CORS_ORIGINS`: comma-separated exact frontend origins.

Never commit real secrets, use the development fallback in a deployed environment, or place passwords/tokens in logs. Use HTTPS in deployment.

## Administrator provisioning

Public registration cannot assign the administrator role. Administrator accounts must be provisioned by a trusted operator through a controlled database operation or a future audited admin-provisioning workflow. Do not expose a public role-update endpoint.

## Security scope and remaining work

Implemented: Argon2 password hashing, email normalization/validation, generic invalid-login responses, signed expiring access tokens, active-account checks, safe profile serialization, role-based route protection and automated tests.

Not implemented yet: email ownership verification, password reset, refresh tokens, rate limiting, account lockout, MFA, admin provisioning UI, and production secret management. These should be considered before public production launch. Logout stores a fingerprint until expiry and protected endpoints reject revoked tokens. Other sessions stay active.
