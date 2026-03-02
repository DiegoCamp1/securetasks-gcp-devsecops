# Security Controls

SecureTasks implements multiple layers of security:

---

## Perimeter Security

- Cloudflare Tunnel (no direct public exposure)
- TLS termination at Cloudflare
- HSTS enabled
- CSP (Content Security Policy)
- COOP / CORP headers
- Referrer-Policy
- Permissions-Policy

---

## Reverse Proxy (Nginx)

- Reverse proxy to backend (127.0.0.1:8000)
- Request rate limiting on:
  - /api endpoints
  - /auth/login
- Separate access and error logs
- Cache-Control configured for API responses
- No directory listing

---

## Server Hardening

- UFW firewall (minimal allowed ports)
- SSH key-only authentication
- Root login disabled
- Fail2ban for:
  - SSH
  - API login protection
- sysctl hardening:
  - Disable IP forwarding
  - Disable redirects
  - Enable SYN cookies
  - Anti-spoofing

---

## Application Security

- JWT access tokens (short-lived)
- Refresh token rotation with DB tracking
- JTI-based refresh invalidation
- Logout revokes refresh tokens
- Anti-enumeration strategy
- Strict CORS policy
- DB not exposed publicly

---

## Database Security

- PostgreSQL on private VM
- No public IP
- Only accessible via private network
- Automated daily backups
- Restore validation procedure

---

## Monitoring

- /health endpoint (liveness)
- /ready endpoint (DB readiness)
- Systemd healthcheck timer
- Automatic restart on failure
