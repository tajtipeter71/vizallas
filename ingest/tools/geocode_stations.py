"""Állomás-koordináták geokódolása OpenStreetMap Nominatim-mal.

Egyszeri/ismételhető segédszkript: a mérőállomások településeit natív néven
legeokódolja, és `db/init/03_coordinates_seed.sql` formában kiírja a lat/lon
értékeket. Élesben NEM fut – a generált seed-et commitoljuk.

Használat (host Pythonnal, csak stdlib):
    python ingest/tools/geocode_stations.py > db/init/03_coordinates_seed.sql

Nominatim használati szabály: valós User-Agent + max 1 kérés/mp.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request

NOMINATIM = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "vizallas-geocoder/1.0 (hydrology hobby project; contact via github)"

# Plauzibilitási határok (Közép-Európa)
LAT_MIN, LAT_MAX = 44.0, 52.0
LON_MIN, LON_MAX = 7.0, 23.0

# code -> (geokódolási lekérdezés [natív név], ISO ország, "megjegyzés")
# Az exonimák (magyar nevek) natív névre fordítva a pontos találatért.
STATIONS: list[tuple[str, str, str, str]] = [
    ("342004", "Pfelling, Bayern", "de", "Duna, Pfelling"),
    ("342002", "Hofkirchen, Bayern", "de", "Duna, Hofkirchen"),
    ("342003", "Passau", "de", "Duna, Passau"),
    ("242011", "Kienstock", "at", "Duna, Kienstock"),
    ("242013", "Korneuburg", "at", "Duna, Korneuburg"),
    ("142301", "Devín, Bratislava", "sk", "Duna, Dévény"),
    ("142302", "Bratislava", "sk", "Duna, Pozsony"),
    ("142306", "Medveďov", "sk", "Duna, Medve"),
    ("442502", "Nagybajcs", "hu", "Duna, Nagybajcs"),
    ("442521", "Gönyű", "hu", "Duna, Gönyű"),
    ("442522", "Komárom", "hu", "Duna, Komárom"),
    ("442025", "Esztergom", "hu", "Duna, Esztergom"),
    ("442527", "Nagymaros", "hu", "Duna, Nagymaros"),
    ("442027", "Budapest", "hu", "Duna, Budapest"),
    ("442028", "Dunaújváros", "hu", "Duna, Dunaújváros"),
    ("442029", "Dunaföldvár", "hu", "Duna, Dunaföldvár"),
    ("442030", "Paks", "hu", "Duna, Paks"),
    ("442031", "Baja", "hu", "Duna, Baja"),
    ("442032", "Mohács", "hu", "Duna, Mohács"),
    ("444226", "Tiszabecs", "hu", "Tisza, Tiszabecs"),
    ("444503", "Tivadar, Szabolcs-Szatmár-Bereg", "hu", "Tisza, Tivadar"),
    ("444227", "Vásárosnamény", "hu", "Tisza, Vásárosnamény"),
    ("444510", "Záhony", "hu", "Tisza, Záhony"),
    ("444228", "Tokaj", "hu", "Tisza, Tokaj"),
    ("444536", "Kisköre", "hu", "Tisza, Kisköre felső"),
    ("444537", "Kisköre", "hu", "Tisza, Kisköre alsó"),
    ("444229", "Szolnok", "hu", "Tisza, Szolnok"),
    ("444230", "Csongrád", "hu", "Tisza, Csongrád"),
    ("444574", "Mindszent, Csongrád-Csanád", "hu", "Tisza, Mindszent"),
    ("444231", "Szeged", "hu", "Tisza, Szeged"),
    ("544030", "Novi Bečej", "rs", "Tisza, Újbecse"),
    ("442558", "Agárd, Gárdony", "hu", "Velencei tó, Agárd"),
    ("442600", "Balaton", "hu", "Balaton átlag (tó középpont)"),
    ("442613", "Fertőrákos", "hu", "Fertő tó, Fertőrákos"),
]


def geocode(query: str, country: str) -> tuple[float, float] | None:
    params = urllib.parse.urlencode(
        {"q": query, "format": "json", "limit": 1, "countrycodes": country}
    )
    req = urllib.request.Request(
        f"{NOMINATIM}?{params}", headers={"User-Agent": USER_AGENT}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if not data:
        return None
    return float(data[0]["lat"]), float(data[0]["lon"])


def main() -> int:
    print("-- Állomás-koordináták (OpenStreetMap Nominatim, településközpont).")
    print("-- Generálva: ingest/tools/geocode_stations.py")
    print("-- Idempotens: a stations táblát frissíti kód alapján.\n")

    failures = []
    for code, query, country, label in STATIONS:
        try:
            result = geocode(query, country)
        except Exception as exc:  # noqa: BLE001
            print(f"-- HIBA {code} {label}: {exc}", file=sys.stderr)
            failures.append(code)
            time.sleep(1.1)
            continue

        if result is None:
            print(f"-- NINCS TALÁLAT {code} {label} (q={query!r})", file=sys.stderr)
            failures.append(code)
            time.sleep(1.1)
            continue

        lat, lon = result
        ok = LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX
        flag = "" if ok else "  -- FIGYELEM: határon kívüli!"
        if not ok:
            print(f"-- GYANÚS {code} {label}: {lat},{lon}", file=sys.stderr)
            failures.append(code)
        print(
            f"UPDATE stations SET lat={lat:.6f}, lon={lon:.6f} "
            f"WHERE code='{code}';  -- {label}{flag}"
        )
        print(f"   ok {code:>7} {label:<28} {lat:.5f}, {lon:.5f}", file=sys.stderr)
        time.sleep(1.1)  # Nominatim: max 1 kérés/mp

    if failures:
        print(f"\n-- FIGYELEM: {len(failures)} állomás kézi ellenőrzést igényel: "
              f"{', '.join(failures)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
