# User Management & Authentication (demo)

This is a minimal demo implementation for the **User Management & Authentication** epic.

Requirements

- Python 3.8+
- See `requirements.txt` in `backend/`

Run locally (from repo root)

```powershell
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.auth.app:app --reload --port 8000
```

Endpoints

- POST /register {"username","password"}
- POST /login {"username","password"}
- GET /me (Authorization: Bearer <token>)

Notes

- This is a demo with an in-memory store. Replace with a real database and secure secret in production.
- Update `SECRET` in `backend/auth/app.py` before using in shared environments.
