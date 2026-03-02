# SecureTasks Backend

Production-like FastAPI backend for SecureTasks.

---

## ✨✨✨ Features

- FastAPI
- PostgreSQL
- SQLAlchemy + Alembic
- JWT Authentication
- User registration (role=user)
- Role-based access control (admin/user)
- Health & readiness checks
- Structured JSON logging
- Request ID tracking
- Production-ready configuration (Gunicorn)

---

## ⚙️ Local Development

### Activate virtual environment

```bash
source .venv/Scripts/activate
Install dependencies
pip install -r requirements.txt
Run migrations
alembic upgrade head
Create admin (dev)
python -m scripts.create_admin
Run dev server
uvicorn app.main:app --reload --port 8000
✨✨✨ Auth
Register
POST /api/v1/auth/register

Creates a new user with role user and returns a JWT token.

Login
POST /api/v1/auth/login

Returns a JWT token.

Me
GET /api/v1/auth/me

Returns current user.

✨✨✨ Role Behavior
user
Can create tasks

Can view only own tasks

Can update only own tasks

Can delete only own tasks

admin
Full access to all tasks

✨✨✨ Production (Linux only)
gunicorn app.main:app -c gunicorn.conf.py
