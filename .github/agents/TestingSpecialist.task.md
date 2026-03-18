# Testing Specialist Task: Add automated tests and CI for auth

Goal

- Provide pytest tests for the auth endpoints and add a GitHub Actions workflow to run them.

Acceptance Criteria

- `tests/test_auth.py` includes tests for register, login, and /me using the test client (FastAPI TestClient).
- A workflow `.github/workflows/test.yml` runs `pip install -r backend/requirements.txt` and `pytest` on push and PR.

Notes

- Mock external services if added later; keep tests fast and deterministic.
