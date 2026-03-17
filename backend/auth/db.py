from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///data/dev.db")

# Ensure directory exists for SQLite file when using a file path
if DATABASE_URL.startswith("sqlite:///"):
    _db_path = DATABASE_URL.split("sqlite:///")[-1]
    _dir = os.path.dirname(os.path.abspath(_db_path))
    if _dir and not os.path.exists(_dir):
        os.makedirs(_dir, exist_ok=True)

engine = create_engine(DATABASE_URL, echo=False)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, nullable=False)
    password: str


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_user_by_username(session: Session, username: str) -> Optional[User]:
    statement = select(User).where(User.username == username)
    result = session.exec(statement).first()
    return result
