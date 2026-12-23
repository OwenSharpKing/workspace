"""Database setup for the order dashboard workspace.

SQLite by default (path in env ORDER_DASHBOARD_DB), auto-seeded on first import.
"""
from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = os.environ.get("ORDER_DASHBOARD_DB", str(BASE_DIR / "data" / "orders.db"))
os.makedirs(Path(DB_PATH).parent, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables and seed deterministic demo data if empty."""
    from app import models  # noqa: F401  (register mappings)

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(models.Customer).count() == 0:
            from app.seed import seed_database

            seed_database(db)
