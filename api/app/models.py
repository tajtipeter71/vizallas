"""Pydantic válaszmodellek."""

from __future__ import annotations

import datetime

from pydantic import BaseModel


class Station(BaseModel):
    id: int
    code: str
    river: str
    name: str
    country: str
    is_lake: bool
    lat: float | None = None
    lon: float | None = None
    latest_date: datetime.date | None = None
    latest_cm: int | None = None


class Measurement(BaseModel):
    date: datetime.date
    water_cm: int | None


class StationDetail(BaseModel):
    id: int
    code: str
    river: str
    name: str
    country: str
    is_lake: bool
    lat: float | None = None
    lon: float | None = None
    first_date: datetime.date | None = None
    last_date: datetime.date | None = None
    count: int


class MeasurementSeries(BaseModel):
    station: str
    river: str
    name: str
    date_from: datetime.date
    date_to: datetime.date
    count: int
    measurements: list[Measurement]
