# ✨✨✨ SecureTasks Frontend

React + Vite frontend for SecureTasks.

Production-like SPA that consumes the FastAPI backend.

---

## ✨✨✨ Tech Stack

- React
- TypeScript
- Vite
- Axios
- React Router

---

## ✨ Features

- JWT login
- User registration
- Protected routes
- Task dashboard
- Create tasks
- Update task status
- Delete tasks
- Auto token injection via Axios interceptor

---

## ✨✨✨ Local Development

### Install dependencies

```bash
npm install
Configure environment
Create .env file:

VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
Run dev server
npm run dev
App runs on:

http://localhost:5173
✨✨✨ Auth Flow
User logs in or registers

Backend returns JWT

Token stored in localStorage (dev phase)

Axios interceptor attaches token

Protected routes require token

✨✨✨ Backend Dependency
Backend must be running at:

http://127.0.0.1:8000
✨✨✨ Production Notes
Env-based API URL

Ready for Dockerization

Token storage will migrate to httpOnly cookies in future phase

