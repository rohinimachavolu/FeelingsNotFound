"""Database engine and session handling (SQLite by default, any SQLAlchemy URL works)."""
from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


_engine = None
_Session = None


def normalize_url(url: str) -> str:
    """Hosted Postgres providers (e.g. Neon) hand out postgres:// or postgresql:// URLs; use the psycopg 3 driver."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def init_engine(url: str | None = None):
    """Create (or recreate) the engine. Tests call this with a temp database URL."""
    global _engine, _Session
    from . import settings as settings_mod

    explicit = url is not None
    url = normalize_url(url or settings_mod.settings.database_url)
    is_sqlite = url.startswith("sqlite")
    if url.startswith("sqlite:///"):
        Path(url.replace("sqlite:///", "", 1)).parent.mkdir(parents=True, exist_ok=True)
    if is_sqlite:
        connect_args = {"check_same_thread": False, "timeout": 30}
    else:
        # Neon's pooled URL goes through PgBouncer in transaction mode: turn off psycopg's
        # server-side prepared statements so they can't collide across pooled backends.
        connect_args = {"prepare_threshold": None}
    # pool_pre_ping: serverless Postgres closes idle connections, so check each one before use.
    _engine = create_engine(url, connect_args=connect_args, future=True, pool_pre_ping=not is_sqlite)
    if url.startswith("sqlite"):
        @event.listens_for(_engine, "connect")
        def _pragmas(dbapi_conn, _):  # WAL lets the admin export read while participants write
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()
    _Session = sessionmaker(bind=_engine, expire_on_commit=False, future=True)
    from . import models  # noqa: F401  (register tables)
    # Schema changes go over Neon's direct (unpooled) connection when it is available.
    direct = None if explicit or is_sqlite else os.getenv("DATABASE_URL_UNPOOLED")
    if direct:
        ddl_engine = create_engine(normalize_url(direct), connect_args=connect_args, future=True)
        try:
            Base.metadata.create_all(ddl_engine)
        finally:
            ddl_engine.dispose()
    else:
        Base.metadata.create_all(_engine)
    return _engine


def get_engine():
    if _engine is None:
        init_engine()
    return _engine


@contextmanager
def session_scope():
    if _Session is None:
        init_engine()
    s = _Session()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
