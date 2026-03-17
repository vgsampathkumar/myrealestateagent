# Developer Task: Implement persistent user store and secure auth

Goal

- Replace the in-memory store in `backend/auth/app.py` with a persistent SQLite implementation using SQLModel or SQLAlchemy.

Acceptance Criteria

- Users are stored in `sqlite:///data/dev.db` with a `users` table (id, username, password_hash).
- Endpoints `/register`, `/login`, `/me` remain compatible.
- Password hashing uses `passlib[bcrypt]` (already present).
- Add simple migration (create table if not exists) at app startup.
- Add one unit test that confirms register -> login -> me works (see `tests/test_auth.py`).

Notes

- Keep the current JWT approach; rotate `SECRET` into env var `AUTH_SECRET`.
- Add database access in a new module `backend/auth/db.py` and keep API code thin.

Please open a PR with changes and include a short implementation note.
