# SecureTasks (DevSecOps Production-like)

Full-stack task management application deployed in Google Cloud with a production-like DevSecOps setup.

## Tech Stack
- **Backend:** FastAPI + Gunicorn (Uvicorn workers) + SQLAlchemy + Alembic
- **Frontend:** React + Vite + TypeScript
- **DB:** PostgreSQL (private VM)
- **Reverse Proxy:** Nginx
- **Exposure:** Cloudflare Tunnel (no public 80/443 on GCP)

## Architecture (GCP)
- **app-vm**
  - Nginx (serves frontend + reverse proxy `/api` -> backend)
  - Gunicorn (bind: `127.0.0.1:8000`)
  - Cloudflared tunnel (ingress -> `127.0.0.1:80`)
  - UFW + Fail2ban + SSH hardening
- **db-vm**
  - PostgreSQL (no public IP)
  - Only reachable via private subnet

See: `docs/architecture.md`

## Security Highlights
- Cloudflare (TLS + WAF) with Tunnel-only exposure (no direct HTTP/HTTPS open on GCP)
- Nginx hardening:
  - Security headers (HSTS, CSP, CORP/COOP, etc.)
  - Request/connection limiting for `/api` and `/auth/login`
  - Log separation + rotation-ready layout
- Server hardening:
  - UFW minimal rules
  - Fail2ban SSH + API login protection
  - SSH: key-only, root disabled
  - sysctl hardening (anti-spoofing, redirects off, syn cookies)
- App security:
  - JWT access tokens + refresh rotation (stored server-side)
  - Anti-enumeration approach
  - Strict CORS strategy (prod-ready)

See: `docs/security.md`

## Local Development
### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# create .env from template
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload

Frontend
cd frontend
npm install
cp .env.example .env
npm run dev
Operations / Runbooks

Deploy: docs/runbook-deploy.md

Incident response: docs/runbook-incident.md

Backup & restore: docs/runbook-backup-restore.md

Roadmap

Dockerfiles + docker-compose

CI/CD (lint + tests + build)

Observability (Prometheus/Grafana)


Luego:

```bash
git add README.md
git commit -m "docs: add professional project README"
git push
