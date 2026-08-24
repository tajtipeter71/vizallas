# Vízállás alkalmazás – Fejlesztési terv

Magyarországi vízállások megjelenítése. Első körben a **Duna** és a **Tisza**
mérőállomásai és azok archív (2002–2025) napi vízállásadatai.

## Technológiai stack (döntés)

| Réteg | Választás | Indoklás |
|-------|-----------|----------|
| Adatbázis | **PostgreSQL 16** | Robusztus, idősor jellegű adatra alkalmas, ingyenes, jól konténerizálható |
| Adatbetöltés | **Python 3.12** (httpx + BeautifulSoup/lxml) | A forrás HTML-táblák parse-olására a Python a legpraktikusabb |
| API | **Python 3.12 + FastAPI + SQLAlchemy** | Gyors, típusos, automatikus OpenAPI dokumentáció; közös nyelv a betöltővel |
| Frontend | **React + Vite + TypeScript** | Gyors dev-élmény; grafikon: Recharts, térkép: Leaflet |
| Orkesztráció | **docker-compose** | Egy paranccsal induló teljes stack |

## Adatmodell (vázlat)

```
stations
  id           SERIAL PK
  code         TEXT UNIQUE   -- pl. '442502'
  file_name    TEXT          -- pl. 'tb442502.htm'
  river        TEXT          -- 'Duna' | 'Tisza' | ...
  name         TEXT          -- 'Nagybajcs'
  country      TEXT          -- HU / AT / DE / SK / RS (határon túli állomások)
  is_lake      BOOLEAN       -- tó-e (Balaton, Velencei, Fertő)

measurements
  station_id   INT FK -> stations.id
  measured_on  DATE          -- napi érték (06 GMT)
  water_cm     INT           -- vízállás cm-ben (NULL = nincs mérés az adott napon)
  UNIQUE (station_id, measured_on)
```

Nagyságrend: 34 állomás × 24 év × 365 nap ≈ 300 ezer mérés → PostgreSQL-nek triviális.

## Adatforrás

- Állomáslista: a `select` mezőből (fájlnév → állomáskód, folyó, név).
- **Archív mérés (2002–2025):** `https://www.hydroinfo.hu/Html/archivum/tb{ÉV}/{fájlnév}`
  - Pl. `https://www.hydroinfo.hu/Html/archivum/tb2002/tb442502.htm`
- **Aktuális évi mérés (2026–):** `https://www.hydroinfo.hu/Html/hidinfo/AktualisEvesTb/{fájlnév}`
  - Pl. `https://www.hydroinfo.hu/Html/hidinfo/AktualisEvesTb/tb442502.htm`
  - Nincs év az URL-ben, mindig az aktuális év adatait adja (napról napra töltődik).

Mindkét forrás **azonos tábla-szerkezetű**: `<pre>` blokk, 31 napi sor × 12 havi oszlop, cm.
A parsernek kezelnie kell:
- **Hiányzó cella:** `-` (archív) **és** `...` / pont (aktuális évi, még ki nem töltött nap) → `NULL`.
- **Negatív értékek:** pl. `-50` cm (alacsony vízállás) → előjeles egész.
- A Min./Átlag/Max. sorok és éves összesítő → ellenőrzésre használható, **nem tároljuk**.

## Fejlesztési fázisok

Minden fázis végén **megállunk és státuszt nézünk**.

### Fázis 0 – Alapok ✅
- Fejlesztési terv, `CLAUDE.md`, repo-struktúra
- `docker-compose.yml` (Postgres + Adminer), `.gitignore`

### Fázis 1 – Adatbázis séma + törzsadat ✅
- `stations` és `measurements` táblák (init SQL)
- 34 mérőállomás seed-elése (folyó, név, kód, ország, tó-flag)
- Indexek (station_id + measured_on)

### Fázis 2 – Adatbetöltő (ingest) ✅
- Python letöltő + HTML parser (két üzemmód, közös parser)
  - `--mode archive --from 2002 --to 2025` – archív évek visszatöltése (egyszeri backfill)
  - `--mode current` – aktuális évi oldal (`AktualisEvesTb`) az összes állomásra
- Minden állomás (Duna, Tisza, tavak is)
- Parser: `-` és `...`/pont → NULL, negatív értékek kezelése
- Idempotens upsert (újrafuttatható), hibatűrés (hiányzó év/cella/állomás)
- Ellenőrzés: betöltött Min/Max vs. forrás összesítő

### Fázis 2b – Napi ütemező ✅
- Dedikált **scheduler konténer** (in-process Python ütemező, ugyanaz az image),
  ami naponta egyszer (`RUN_AT`, alap 05:30) futtatja: `ingest --mode current`
- Így az aktuális évi napi értékek automatikusan frissülnek (a mai/tegnapi
  frissen publikált napok bekerülnek, a jövőbeli `...` cellák NULL-ban maradnak)
- **Év-váltás kezelése:** amikor egy év lezárul, a végleges (validált) adat az
  archívba kerül át. Ezért **januárban** (`ARCHIVE_REFRESH_MONTH`) a napi futás
  emellett lefuttatja az **előző év** archív újrahúzását (`--mode archive`),
  amíg az archív publikálásra kerül – év végi korrekciókat is behúzza.
- `RUN_ON_START`: induláskori catch-up futás (leállás utánra); idempotens

### Fázis 3 – API ✅
- FastAPI végpontok:
  - `GET /stations` – állomások listája (szűrhető folyóra)
  - `GET /stations/{code}/measurements?from=&to=` – idősor
  - `GET /stations/{code}/latest` – legfrissebb érték
  - `GET /health`
- CORS a frontendhez, OpenAPI dokumentáció `/docs`-on

### Fázis 4 – Frontend ✅
- Állomáslista/kereső (folyó szerint csoportosítva)
- Kiválasztott állomás idősor-grafikonja (év/időszak választóval)
- Térkép az állomásokkal (opcionális, ha van koordináta)

### Fázis 5 – Integráció + finomítás ✅
- Teljes docker-compose (db + api + frontend + scheduler) egy paranccsal
- README, üzemeltetési leírás

## Nyitott kérdések / későbbi bővítés
- ✅ Állomás-koordináták: OSM Nominatim geokódolással (településközpont),
  `db/init/03_coordinates_seed.sql`, generátor: `ingest/tools/geocode_stations.py`.
  Az API visszaadja a `lat`/`lon`-t → Fázis 4 térkép megvalósítható.
- Balaton/Velencei/Fertő tavak: első körön kívül, de a séma és a betöltés kezeli.
- **Publikálás:** ✅ előkészítve – `cloudflared` service a compose-ban (`publish`
  profil), token a `.env`-ben (`TUNNEL_TOKEN`). Public hostname service:
  `http://frontend:80`. Lásd README „Publikálás Cloudflare Tunnel-lel".
  Hátralévő: éles token + hostname beállítása a dashboardon.
- **Robusztusság:** ✅ DB-újraindulás kezelve – az API a megszakadt pool-kapcsolatot
  eldobja és friss kapcsolattal újrapróbál (`api/app/db.py`). Tesztelve:
  `docker compose restart db` után a `/health` magától helyreáll.
