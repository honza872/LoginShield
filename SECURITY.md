# Security controls and remaining risk

- Passwords: Werkzeug checks the supplied password against a salted scrypt hash.
- Secrets: SECRET_KEY signs sessions. The local .env file is ignored by Git and Docker. GitHub Actions uses its repository secret. Kubernetes uses a Secret created at deployment time.
- Login: generic error messages, a counter per source IP and temporary blocking after three failures.
- Session: signed, HttpOnly and SameSite=Lax cookies, 15-minute lifetime, and token checks on POST forms.
- Logging: timestamps, event type and source IP only; not passwords, tokens or secret keys. The dashboard requires login.
- SQL: queries use bound ? parameters.
- Delivery: partner reviews and required CI checks should protect main, and Docker builds exclude private files.

## Remaining risk

SQLite and the failed-login counters are local to each Pod. In a two-replica deployment, one Pod does not know about failures recorded by the other, and deletion of a Pod loses its local event records. This is an intentionally simple classroom demonstration, not a production-ready account-protection system. A shared database and a shared rate limiter would resolve this issue. Production should also use HTTPS, secure cookies and a production WSGI server.

GitHub rules, CI runs, Docker and Kubernetes must be verified in the actual lab environment; this file describes expected controls, not evidence that they ran.
