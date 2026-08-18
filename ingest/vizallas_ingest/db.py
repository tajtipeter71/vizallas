"""Adatbázis-hozzáférés az adatbetöltőhöz (psycopg2)."""

from __future__ import annotations

import datetime
import os

import psycopg2
from psycopg2.extras import execute_values


def connect() -> "psycopg2.extensions.connection":
    """Kapcsolat env változókból (PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE),
    vagy egyben DATABASE_URL-ből, ha meg van adva."""
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        return psycopg2.connect(dsn)
    return psycopg2.connect(
        host=os.getenv("PGHOST", "db"),
        port=int(os.getenv("PGPORT", "5432")),
        user=os.getenv("PGUSER", "vizallas"),
        password=os.getenv("PGPASSWORD", "vizallas"),
        dbname=os.getenv("PGDATABASE", "vizallas"),
    )


def load_stations(conn) -> list[dict]:
    """Állomások listája (id, code, file_name, river, name)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, code, file_name, river, name FROM stations ORDER BY sort_order"
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def upsert_measurements(
    conn,
    station_id: int,
    year: int,
    triples: list[tuple[int, int, int]],
) -> int:
    """(hónap, nap, érték) hármasokat upsertel az adott állomásra/évre.

    Idempotens: ütközéskor felülírja a water_cm értéket.
    Visszatér a beírt sorok számával.
    """
    if not triples:
        return 0
    rows = [
        (station_id, datetime.date(year, month, day), value)
        for (month, day, value) in triples
    ]
    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO measurements (station_id, measured_on, water_cm)
            VALUES %s
            ON CONFLICT (station_id, measured_on)
            DO UPDATE SET water_cm = EXCLUDED.water_cm
            """,
            rows,
        )
    return len(rows)
