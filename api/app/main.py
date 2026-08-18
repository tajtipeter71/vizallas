"""Vízállás API – FastAPI alkalmazás."""

from __future__ import annotations

import datetime
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from . import db
from .models import (
    Measurement,
    MeasurementSeries,
    Station,
    StationDetail,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_pool()
    yield
    db.close_pool()


app = FastAPI(
    title="Vízállás API",
    description="Magyarországi vízállások (Duna, Tisza és tavak) – hydroinfo.hu adatok alapján.",
    version="1.0.0",
    lifespan=lifespan,
)

_cors = os.getenv("CORS_ORIGINS", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _cors == "*" else [o.strip() for o in _cors.split(",")],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    row = db.query_one("SELECT count(*) AS n FROM measurements")
    return {"status": "ok", "measurements": row["n"] if row else 0}


@app.get("/rivers", response_model=list[str])
def rivers() -> list[str]:
    rows = db.query_all(
        "SELECT river FROM stations GROUP BY river ORDER BY min(sort_order)"
    )
    return [r["river"] for r in rows]


@app.get("/stations", response_model=list[Station])
def list_stations(river: str | None = Query(None, description="Szűrés folyóra")) -> list[Station]:
    sql = """
        SELECT s.id, s.code, s.river, s.name, s.country, s.is_lake, s.lat, s.lon,
               lm.measured_on AS latest_date, lm.water_cm AS latest_cm
        FROM stations s
        LEFT JOIN LATERAL (
            SELECT measured_on, water_cm
            FROM measurements m
            WHERE m.station_id = s.id AND m.water_cm IS NOT NULL
            ORDER BY measured_on DESC
            LIMIT 1
        ) lm ON TRUE
        {where}
        ORDER BY s.sort_order
    """
    params: tuple = ()
    where = ""
    if river:
        where = "WHERE s.river = %s"
        params = (river,)
    return db.query_all(sql.format(where=where), params)


@app.get("/stations/{code}", response_model=StationDetail)
def station_detail(code: str) -> dict:
    row = db.query_one(
        """
        SELECT s.id, s.code, s.river, s.name, s.country, s.is_lake, s.lat, s.lon,
               min(m.measured_on) AS first_date,
               max(m.measured_on) AS last_date,
               count(m.*) AS count
        FROM stations s
        LEFT JOIN measurements m ON m.station_id = s.id
        WHERE s.code = %s
        GROUP BY s.id, s.code, s.river, s.name, s.country, s.is_lake, s.lat, s.lon
        """,
        (code,),
    )
    if row is None:
        raise HTTPException(status_code=404, detail=f"Nincs ilyen állomás: {code}")
    return row


@app.get("/stations/{code}/latest", response_model=Measurement)
def station_latest(code: str) -> dict:
    row = db.query_one(
        """
        SELECT m.measured_on AS date, m.water_cm
        FROM measurements m
        JOIN stations s ON s.id = m.station_id
        WHERE s.code = %s AND m.water_cm IS NOT NULL
        ORDER BY m.measured_on DESC
        LIMIT 1
        """,
        (code,),
    )
    if row is None:
        raise HTTPException(status_code=404, detail=f"Nincs mérés vagy állomás: {code}")
    return row


@app.get("/stations/{code}/measurements", response_model=MeasurementSeries)
def station_measurements(
    code: str,
    date_from: datetime.date | None = Query(None, alias="from"),
    date_to: datetime.date | None = Query(None, alias="to"),
) -> dict:
    station = db.query_one(
        "SELECT id, code, river, name FROM stations WHERE code = %s", (code,)
    )
    if station is None:
        raise HTTPException(status_code=404, detail=f"Nincs ilyen állomás: {code}")

    # Alapértelmezett tartomány: az utolsó elérhető évtől az utolsó mérésig
    if date_to is None:
        last = db.query_one(
            "SELECT max(measured_on) AS d FROM measurements WHERE station_id = %s",
            (station["id"],),
        )
        date_to = last["d"] if last and last["d"] else datetime.date.today()
    if date_from is None:
        date_from = date_to - datetime.timedelta(days=365)

    if date_from > date_to:
        raise HTTPException(status_code=400, detail="A 'from' nem lehet későbbi mint a 'to'.")

    rows = db.query_all(
        """
        SELECT measured_on AS date, water_cm
        FROM measurements
        WHERE station_id = %s AND measured_on BETWEEN %s AND %s
        ORDER BY measured_on
        """,
        (station["id"], date_from, date_to),
    )
    return {
        "station": station["code"],
        "river": station["river"],
        "name": station["name"],
        "date_from": date_from,
        "date_to": date_to,
        "count": len(rows),
        "measurements": rows,
    }
