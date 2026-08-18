"""Napi ütemező az adatbetöltéshez (konténer-natív, cron helyett).

Egy egyszerű, időzóna-helyes ciklus, ami naponta egyszer, a megadott
időpontban (``RUN_AT``) lefuttatja a betöltést:

* **Mindig:** ``--mode current`` – az aktuális naptári év napi frissítése.
* **Januárban:** ``--mode archive`` az **előző évre** – amikor egy év
  lezárul, a végleges (validált) adat az archívba kerül át; januárban
  napi szinten frissítjük az előző évet, amíg az archív publikálásra kerül
  (idempotens, ezért biztonságos ismételten futtatni).

Környezeti változók:
    RUN_AT        futás időpontja, HH:MM (alap: 05:30, Europe/Budapest)
    RUN_ON_START  induláskor azonnal fusson-e egyszer (alap: true) – így
                  leállás utáni catch-up is megtörténik
    ARCHIVE_REFRESH_MONTH  melyik hónapban frissítsük az előző évet (alap: 1 = január)
"""

from __future__ import annotations

import datetime as dt
import logging
import os
import time

from . import db, fetch
from .main import run_archive, run_current, _setup_logging

log = logging.getLogger("vizallas.scheduler")


def _parse_hhmm(value: str) -> tuple[int, int]:
    hh, mm = value.strip().split(":")
    return int(hh), int(mm)


def _seconds_until(hour: int, minute: int) -> float:
    now = dt.datetime.now()
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += dt.timedelta(days=1)
    return (target - now).total_seconds()


def do_run(delay: float, archive_month: int) -> None:
    """Egy ütemezett futás: current + (januárban) előző év archívja."""
    conn = db.connect()
    client = fetch.make_client()
    try:
        stations = db.load_stations(conn)
        today = dt.date.today()
        log.info("Ütemezett futás – %s, állomások: %d", today.isoformat(), len(stations))

        run_current(conn, client, stations, delay)

        if today.month == archive_month:
            prev = today.year - 1
            log.info("Év-váltás kezelése: előző év (%d) archív frissítése", prev)
            run_archive(conn, client, stations, prev, prev, delay)
    finally:
        client.close()
        conn.close()


def main() -> int:
    _setup_logging()
    run_at = os.getenv("RUN_AT", "05:30")
    run_on_start = os.getenv("RUN_ON_START", "true").lower() in {"1", "true", "yes"}
    archive_month = int(os.getenv("ARCHIVE_REFRESH_MONTH", "1"))
    delay = float(os.getenv("INGEST_DELAY", "0.2"))
    hour, minute = _parse_hhmm(run_at)

    log.info("Scheduler indul. Napi futás: %02d:%02d, induláskori futás: %s",
             hour, minute, run_on_start)

    if run_on_start:
        try:
            do_run(delay, archive_month)
        except Exception:  # noqa: BLE001 – a ciklus ne álljon le hibán
            log.exception("Hiba az induláskori futásban")

    while True:
        secs = _seconds_until(hour, minute)
        next_at = dt.datetime.now() + dt.timedelta(seconds=secs)
        log.info("Következő futás: %s (%.0f perc múlva)",
                 next_at.strftime("%Y-%m-%d %H:%M"), secs / 60)
        time.sleep(secs)
        try:
            do_run(delay, archive_month)
        except Exception:  # noqa: BLE001
            log.exception("Hiba az ütemezett futásban")


if __name__ == "__main__":
    raise SystemExit(main())
