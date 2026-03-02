# Architecture Overview

SecureTasks is deployed in a production-like DevSecOps setup using Google Cloud Platform.

## Infrastructure

### 1️⃣ app-vm (Application Server)

Runs:

- Nginx (reverse proxy + frontend static files)
- Gunicorn (FastAPI backend, bound to 127.0.0.1:8000)
- Cloudflared Tunnel (no public ports exposed)
- UFW firewall
- Fail2ban
- Healthcheck + self-healing via systemd

Network exposure:
- No public 80/443 ports open in GCP firewall
- Only SSH restricted by IP
- Public access exclusively through Cloudflare Tunnel

Flow:

User → Cloudflare → Tunnel → Nginx → Gunicorn → PostgreSQL (private network)

---

### 2️⃣ db-vm (Database Server)

Runs:

- PostgreSQL
- Private IP only (no public IP)
- Accessible only from app-vm via private VPC subnet

Security:

- UFW restrictive rules
- No external DB exposure
- Backup automation enabled

---

## Application Layers

Backend (FastAPI):

- Routes (API layer)
- Services (business logic)
- Schemas (validation)
- Models (SQLAlchemy ORM)
- Alembic migrations
- JWT access + refresh rotation

Frontend (React + Vite):

- Axios client with Authorization header
- Access token stored in memory
- Refresh token stored as HttpOnly cookie
- Protected routes handling 401 responses

---

## Operational Features

- Health endpoints:
  - /api/v1/health (liveness)
  - /api/v1/ready (readiness + DB check)
- Systemd healthcheck timer
- Automatic restart (self-healing)
- Automated PostgreSQL backups
- Backup restore validation
