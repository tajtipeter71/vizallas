# CLAUDE.md

Útmutató a repóban dolgozó Claude Code (és fejlesztők) számára.

## Mi ez a projekt

Docker-alapú fullstack alkalmazás, ami a magyarországi vízállásokat jeleníti meg.
Első körben a **Duna** és a **Tisza** mérőállomásai + archív (2002–2025) napi vízállás.
Adatforrás: `hydroinfo.hu` archív HTML táblák (lásd `FEJLESZTESI_TERV.md`).

## Architektúra

```
vizallas/
├── db/            PostgreSQL init SQL (séma + seed)
├── ingest/        Python adatbetöltő (letöltés + HTML parse + upsert)
├── api/           FastAPI backend (SQLAlchemy)
├── frontend/      React + Vite + TypeScript
├── docker-compose.yml
├── FEJLESZTESI_TERV.md   fázisokra bontott terv
└── CLAUDE.md
```

- **DB**: PostgreSQL 16
- **API + ingest**: Python 3.12, FastAPI, SQLAlchemy, httpx, BeautifulSoup/lxml
- **Frontend**: React + Vite + TypeScript, Recharts (grafikon), Leaflet (térkép)

## Adatmodell

- `stations(id, code, file_name, river, name, country, is_lake)`
- `measurements(station_id, measured_on, water_cm)` — UNIQUE(station_id, measured_on)

Az állomás fájlneve (`tb442502.htm`) → állomáskód a `tb` prefix és `.htm` levágásával (`442502`).

Két adatforrás, azonos tábla-szerkezet:
- **Archív (2002–2025):** `https://www.hydroinfo.hu/Html/archivum/tb{ÉV}/{fájlnév}`
- **Aktuális év (2026–):** `https://www.hydroinfo.hu/Html/hidinfo/AktualisEvesTb/{fájlnév}` (nincs év az URL-ben)

A napi értékeket **cron** frissíti az aktuális évi forrásból (`ingest --mode current`).

## Gyakori parancsok

```bash
# Teljes stack indítása
docker compose up -d

# Csak az adatbázis
docker compose up -d db

# Egyszeri adatbetöltés kézzel
docker compose run --rm ingest --mode current
docker compose run --rm ingest --mode archive --from 2002 --to 2025

# A napi ütemező (scheduler service) automatikusan indul 'up'-nál:
#   - naponta RUN_AT-kor: --mode current
#   - januárban emellett az előző év archív újrahúzása (év-váltás)
docker compose logs -f scheduler

# DB elérése
docker compose exec db psql -U vizallas -d vizallas

# Frontend:  http://localhost:3000
# API/dokumentáció (OpenAPI): http://localhost:8000/docs
# Adminer (DB webes UI): http://localhost:8082
```

## Konvenciók

- A parser a `-` **és** a `...`/pont cellát hiányzó mérésnek (NULL) tekinti, nem 0-nak.
- A vízállás lehet **negatív** (pl. -50 cm) — előjeles egészként kell olvasni.
- Az ingest **idempotens**: újrafuttatható, upsert-tel dolgozik.
- A Min./Átlag/Max. és éves összesítő sorokat **nem** tároljuk, csak ellenőrzésre használhatók.
- Kommunikáció és dokumentáció: magyar. Kód, változónevek: angol.

## Fejlesztési munkamódszer

A fejlesztés **fázisokra bontott** (lásd `FEJLESZTESI_TERV.md`).
**Minden fázis végén megállunk és státuszt egyeztetünk**, mielőtt továbblépnénk.
