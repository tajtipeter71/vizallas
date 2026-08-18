"""Adatbázis-kapcsolat kezelése az API-hoz (psycopg2 connection pool)."""

from __future__ import annotations

import os
from contextlib import contextmanager

from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

_pool: ThreadedConnectionPool | None = None


def init_pool() -> None:
    global _pool
    if _pool is not None:
        return
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        _pool = ThreadedConnectionPool(1, 10, dsn)
    else:
        _pool = ThreadedConnectionPool(
            1,
            10,
            host=os.getenv("PGHOST", "db"),
            port=int(os.getenv("PGPORT", "5432")),
            user=os.getenv("PGUSER", "vizallas"),
            password=os.getenv("PGPASSWORD", "vizallas"),
            dbname=os.getenv("PGDATABASE", "vizallas"),
        )


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.closeall()
        _pool = None


@contextmanager
def cursor():
    """RealDictCursor kontextus, automatikus visszaadással a poolba."""
    assert _pool is not None, "A connection pool nincs inicializálva"
    conn = _pool.getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        conn.commit()
    finally:
        _pool.putconn(conn)


def query_all(sql: str, params: tuple = ()) -> list[dict]:
    with cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


def query_one(sql: str, params: tuple = ()) -> dict | None:
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()
