from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from passlib.context import CryptContext
import jwt
from typing import Optional

from sqlmodel import Session
from .db import create_db_and_tables, engine, User, get_user_by_username

SECRET = "change-this-secret-to-a-secure-one"

app = FastAPI(title="User Management & Authentication (demo)")

# password hashing context (use pbkdf2_sha256 to avoid bcrypt 72-byte limit)
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class RegisterRequest(BaseModel):
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


def create_token(username: str) -> str:
    payload = {"sub": username}
    return jwt.encode(payload, SECRET, algorithm="HS256")


def verify_token(auth_header: Optional[str]) -> str:
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid Authorization header")
    token = parts[1]
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Ensure DB and tables exist when module is imported (helpful for tests/TestClient)
create_db_and_tables()


@app.post("/register")
def register(req: RegisterRequest):
    with Session(engine) as session:
        existing = get_user_by_username(session, req.username)
        if existing:
            raise HTTPException(status_code=400, detail="username already exists")
        pw_hash = pwd_context.hash(req.password)
        user = User(username=req.username, password=pw_hash)
        session.add(user)
        session.commit()
        session.refresh(user)
        return {"username": user.username, "id": user.id}


@app.post("/login")
def login(req: LoginRequest):
    with Session(engine) as session:
        user = get_user_by_username(session, req.username)
        if not user or not pwd_context.verify(req.password, user.password):
            raise HTTPException(status_code=401, detail="invalid credentials")
        token = create_token(req.username)
        return {"access_token": token, "token_type": "bearer"}


@app.get("/me")
def me(authorization: Optional[str] = Header(None)):
    username = verify_token(authorization)
    with Session(engine) as session:
        user = get_user_by_username(session, username)
        if not user:
            raise HTTPException(status_code=404, detail="user not found")
        return {"username": user.username, "id": user.id}
