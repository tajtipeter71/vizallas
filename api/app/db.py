"""Adatbázis-hozzáférés az API-hoz (psycopg2 connection pool).

Robusztus a DB újraindulására: ha egy pool-beli kapcsolat megszakadt
(pl. a Postgres újraindult), a hibás kapcsolatot eldobjuk a poolból, és
friss kapcsolattal újrapróbáljuk a lekérdezést – így nem marad "beragadt"
halott kapcsolat, ami minden kérést elrontana az API újraindításáig.
"""

from __future__ import annotations

import logging
import os

from psycopg2 import InterfaceError, OperationalError
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

log = logging.getLogger("vizallas.api.db")

# Ezekre a hibákra tekintjük a kapcsolatot halottnak és próbálunk újra.
_STALE_ERRORS = (OperationalError, InterfaceError)
# Hány friss kapcsolattal próbáljuk újra (a poolban több halott is lehet).
_MAX_RETRIES = 3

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


def _run_once(sql: str, params: tuple, fetch: str):
    """Egy próbálkozás egyetlen pool-beli kapcsolattal.

    Sikeres lefutásnál commitol és visszaadja a kapcsolatot a poolba.
    Megszakadt kapcsolatnál a kapcsolatot ELDOBJA (close=True), és tovább dobja
    a hibát, hogy a hívó friss kapcsolattal újrapróbálhasson.
    """
    assert _pool is not None, "A connection pool nincs inicializálva"
    conn = _pool.getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            if fetch == "all":
                result = list(cur.fetchall())
            elif fetch == "one":
                result = cur.fetchone()
            else:
                result = None
        conn.commit()
    except _STALE_ERRORS:
        # Megszakadt kapcsolat -> ne kerüljön vissza a poolba.
        _pool.putconn(conn, close=True)
        raise
    except Exception:
        try:
            conn.rollback()
        except Exception:  # noqa: BLE001
            pass
        _pool.putconn(conn)
        raise
    else:
        _pool.putconn(conn)
        return result


def _execute(sql: str, params: tuple, fetch: str):
    last_exc: Exception | None = None
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            return _run_once(sql, params, fetch)
        except _STALE_ERRORS as exc:
            last_exc = exc
            log.warning(
                "Megszakadt DB-kapcsolat (%d/%d), újrapróbálom friss kapcsolattal: %s",
                attempt, _MAX_RETRIES, exc,
            )
    assert last_exc is not None
    raise last_exc


def query_all(sql: str, params: tuple = ()) -> list[dict]:
    return _execute(sql, params, "all")


def query_one(sql: str, params: tuple = ()) -> dict | None:
    return _execute(sql, params, "one")
