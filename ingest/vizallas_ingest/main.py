"""CLI belépési pont az adatbetöltéshez.

Példák:
    python -m vizallas_ingest --mode current
    python -m vizallas_ingest --mode archive --from 2002 --to 2025
    python -m vizallas_ingest --mode archive --from 2019 --to 2019 --station 442502
"""

from __future__ import annotations

import argparse
import datetime
import logging
import sys
import time

from . import db, fetch, parser

log = logging.getLogger("vizallas.ingest")


def _setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )


def _ingest_page(conn, client, station, url, fallback_year) -> tuple[int, str]:
    """Egy oldal letöltése + feldolgozás + upsert. (beírt sorok, státusz)."""
    raw = fetch.fetch(client, url)
    if raw is None:
        return 0, "nincs oldal (404)"
    page = parser.parse(raw, fallback_year=fallback_year)
    if page.year is None or not page.rows:
        raise ValueError(f"Értelmezhetetlen mérési tábla: {url}")
    triples = page.measurements()
    n = db.upsert_measurements(conn, station["id"], page.year, triples)
    return n, f"{page.year}: {n} nap"


def _run_status(total: int, failures: int) -> int:
    if total == 0:
        log.error("A futás nem töltött be mérést (hibás oldalak: %d).", failures)
        return 1
    if failures:
        log.warning("Részleges adatbetöltés: %d oldal feldolgozása sikertelen.", failures)
        return 3
    return 0


def run_current(conn, client, stations, delay: float) -> int:
    total = 0
    failures = 0
    for st in stations:
        url = fetch.current_url(st["file_name"])
        try:
            n, status = _ingest_page(conn, client, st, url, datetime.date.today().year)
            conn.commit()
            total += n
            log.info("[current] %-9s %-14s %s", st["river"], st["name"], status)
        except Exception as exc:  # noqa: BLE001 – egy állomás hibája ne állítson le mindent
            conn.rollback()
            failures += 1
            log.warning("[current] %-9s %-14s HIBA: %s", st["river"], st["name"], exc)
        time.sleep(delay)
    log.info("Kész (current). Összesen beírt/frissített napok: %d", total)
    return _run_status(total, failures)


def run_archive(conn, client, stations, year_from, year_to, delay: float) -> int:
    total = 0
    failures = 0
    for year in range(year_from, year_to + 1):
        year_total = 0
        for st in stations:
            url = fetch.archive_url(st["file_name"], year)
            try:
                n, status = _ingest_page(conn, client, st, url, year)
                conn.commit()
                year_total += n
                if n:
                    log.info("[%d] %-9s %-14s %s", year, st["river"], st["name"], status)
            except Exception as exc:  # noqa: BLE001
                conn.rollback()
                failures += 1
                log.warning("[%d] %-9s %-14s HIBA: %s", year, st["river"], st["name"], exc)
            time.sleep(delay)
        log.info("--- %d év kész: %d nap ---", year, year_total)
        total += year_total
    log.info("Kész (archive %d-%d). Összesen beírt/frissített napok: %d",
             year_from, year_to, total)
    return _run_status(total, failures)


def main(argv: list[str] | None = None) -> int:
    _setup_logging()
    ap = argparse.ArgumentParser(description="Vízállás adatbetöltő")
    ap.add_argument("--mode", choices=["current", "archive"], required=True)
    ap.add_argument("--from", dest="year_from", type=int, default=2002)
    ap.add_argument("--to", dest="year_to", type=int, default=2025)
    ap.add_argument("--station", help="csak ez az állomáskód (pl. 442502)")
    ap.add_argument("--delay", type=float, default=0.25,
                    help="késleltetés kérések között másodpercben (udvariasság)")
    args = ap.parse_args(argv)

    conn = db.connect()
    try:
        stations = db.load_stations(conn)
        if args.station:
            stations = [s for s in stations if s["code"] == args.station]
            if not stations:
                log.error("Nincs ilyen állomáskód: %s", args.station)
                return 2
        log.info("Állomások: %d, mód: %s", len(stations), args.mode)

        client = fetch.make_client()
        try:
            if args.mode == "current":
                return run_current(conn, client, stations, args.delay)
            return run_archive(conn, client, stations, args.year_from, args.year_to, args.delay)
        finally:
            client.close()
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
