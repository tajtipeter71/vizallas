# 💧 Vízállás – Duna & Tisza

Docker-alapú fullstack alkalmazás a magyarországi vízállások megjelenítésére.
Első körben a **Duna** és a **Tisza** (valamint a Balaton, Velencei- és Fertő-tó)
mérőállomásainak **napi vízállása 2002-től napjainkig**.

Adatforrás: [hydroinfo.hu](https://www.hydroinfo.hu) archív és aktuális évi HTML táblák.

![stack](https://img.shields.io/badge/PostgreSQL-16-blue) ![stack](https://img.shields.io/badge/FastAPI-Python_3.12-green) ![stack](https://img.shields.io/badge/React-Vite_TS-61dafb)

![A Vízállás alkalmazás állomáslistája, Budapest egyéves vízállásgrafikonja és az interaktív térkép](docs/vizallas-budapest.png)

## Mit tud

- **34 mérőállomás** folyó szerint csoportosítva, legfrissebb értékkel
- **Idősor-grafikon** időszakválasztóval (1 hónap / 1 év / 5 év / teljes)
- **CSV-export** a kiválasztott állomás megjelenített időszakához
- **Interaktív térkép** (Leaflet + OSM): kiválasztásra középre áll, címkével
- Napi **automatikus frissítés** (ütemező), év-váltás kezelésével
- Negatív vízállások és hiányzó mérések helyes kezelése

## Architektúra

```
┌───────────┐   /api    ┌──────────┐        ┌──────────────┐
│ frontend  │──────────▶│   api    │───────▶│  PostgreSQL  │
│ nginx+SPA │  (proxy)  │ FastAPI  │        │              │
└───────────┘           └──────────┘        └──────────────┘
   :3000                    :8000            ▲   :5433 (host)
                                             │
                         ┌──────────┐        │  napi frissítés
                         │scheduler │────────┘  (current + jan: archív)
                         │ (ingest) │
                         └──────────┘
```

| Réteg | Technológia | Mappa |
|-------|-------------|-------|
| Adatbázis | PostgreSQL 16 | `db/` |
| Adatbetöltő + ütemező | Python 3.12, httpx, psycopg2 | `ingest/` |
| API | FastAPI, SQLAlchemy-mentes (psycopg2 pool) | `api/` |
| Frontend | React + Vite + TypeScript, Recharts, Leaflet | `frontend/` |

## Gyorsindítás

Előfeltétel: Docker + Docker Compose.

```bash
# 1) Teljes stack indítása (db, api, frontend, scheduler, adminer)
docker compose up -d

# 2) Egyszeri archív feltöltés 2002–2025 (első indítás után, ~pár perc)
docker compose run --rm ingest --mode archive --from 2002 --to 2025
```

Az **aktuális év** adatait a scheduler induláskor és naponta automatikusan betölti.
A mérések számát a [`/health`](http://localhost:8000/health) végpont `measurements`
mezőjében ellenőrizheted. Ha ez nulla, nézd meg a futás kimenetét és az ütemező
naplóját (`docker compose logs scheduler`).

### Elérhetőségek

| Szolgáltatás | URL |
|--------------|-----|
| 🌐 Frontend | http://localhost:3000 |
| 🔌 API + OpenAPI dokumentáció | http://localhost:8000/docs |
| 🗄️ Adminer (DB webes UI) | http://localhost:8082 |
| 🐘 PostgreSQL (host) | `localhost:5433` (user/pw/db: `vizallas`) |

## Adatbetöltés (ingest)

Idempotens (újrafuttatható, upsert-tel dolgozik).
A CLI `1`-et ad vissza, ha egyetlen mérést sem sikerült betölteni, és `3`-at,
ha mérések bekerültek, de egyes oldalak letöltése vagy feldolgozása hibát jelzett.

```bash
# Aktuális év frissítése (minden állomás)
docker compose run --rm ingest --mode current

# Archív évek (tartomány)
docker compose run --rm ingest --mode archive --from 2002 --to 2025

# Egy állomás egy éve (hibakereséshez)
docker compose run --rm ingest --mode archive --from 2013 --to 2013 --station 442502
```

### Napi ütemező

A `scheduler` szolgáltatás `up`-nál automatikusan indul:

- **naponta `RUN_AT`-kor** (alap 05:30): `ingest --mode current`
- **januárban**: emellett az **előző év** archív újrahúzása – amikor egy év
  lezárul, a végleges adat az archívba kerül át (`ARCHIVE_REFRESH_MONTH`)
- **induláskor**: catch-up futás (`RUN_ON_START`)

```bash
docker compose logs -f scheduler
```

## API végpontok

| Végpont | Leírás |
|---------|--------|
| `GET /health` | állapot + mérésszám |
| `GET /rivers` | folyók listája |
| `GET /stations[?river=Duna]` | állomások + legfrissebb érték + koordináták |
| `GET /stations/{code}` | állomás részletei (adattartomány, darabszám) |
| `GET /stations/{code}/latest` | legfrissebb mérés |
| `GET /stations/{code}/measurements?from=&to=` | idősor (alap: utolsó 365 nap) |

## Adatmodell

- `stations(id, code, file_name, river, name, country, is_lake, sort_order, lat, lon)`
- `measurements(station_id, measured_on, water_cm)` — `UNIQUE(station_id, measured_on)`

Az állomás fájlneve (`tb442502.htm`) → állomáskód a `tb` prefix és `.htm` levágásával (`442502`).
Az állomás-koordináták OSM Nominatim geokódolással készültek (`ingest/tools/geocode_stations.py`).

## Fejlesztés

A fejlesztés fázisokra bontott – lásd [FEJLESZTESI_TERV.md](FEJLESZTESI_TERV.md).
Repó-útmutató Claude Code / fejlesztők számára: [CLAUDE.md](CLAUDE.md).

## Publikálás Cloudflare Tunnel-lel

A stack Cloudflare Tunnel (**cloudflared**) mögött, egy aldomain-en tehető közzé.
Az egy-origin felállás (nginx a `/api`-t proxyzza) miatt CORS nélkül, tisztán működik.

1. **Env előkészítése:**
   ```bash
   cp .env.example .env
   ```
2. **Tunnel létrehozása** a Cloudflare Zero Trust dashboardon:
   `Networks → Tunnels → Create a tunnel → Cloudflared`.
   Másold ki a **tokent** (a `docker run ... --token <TOKEN>` parancsból), és tedd a
   `.env`-be: `TUNNEL_TOKEN=<TOKEN>`.
3. **Public hostname** hozzáadása a tunnelhez:
   - Subdomain/domain: pl. `vizallas.pelda.hu`
   - **Service:** `http://frontend:80`  ← a compose belső hálózatán ez a frontend
4. **Indítás a tunnellel:**
   ```bash
   docker compose --profile publish up -d
   ```
   A `cloudflared` konténer csak a `publish` profillal indul, a normál `up` nem érinti.

Napló: `docker compose logs -f cloudflared`.

> Élesítés előtt érdemes a `.env`-ben erős `POSTGRES_PASSWORD`-öt beállítani
> (**az első DB-init előtt**, lásd a `.env.example` figyelmeztetését), és a
> `CORS_ORIGINS`-t a nyilvános domainre szűkíteni.

### Port-kihelyezés (keményítés)

A Cloudflared a **belső Docker-hálózaton** éri el a `frontend`-et, ezért publikus
bejövő portra nincs szükség. A veszélyes szolgáltatások host-portja ezért csak a
szerver gépéről elérhető (`127.0.0.1`), kívülről nem:

- **Postgres** – `127.0.0.1:5433`
- **Adminer** – `127.0.0.1:8082`

Az API portja (`8000`) szintén a `127.0.0.1` címen érhető el. A frontend
(`3000`) alapból minden interfészen figyel. Tunnel mögötti telepítésnél a
frontend host-portját is helyi címre kötheted.

## Licenc / adatok

A projekt kódja [MIT-licenc](LICENSE) alatt érhető el. A mérések forrása a
[Hydroinfo](https://www.hydroinfo.hu), az alapértelmezett térképé az OpenStreetMap.
A kód licence a külső adatforrásokra nem terjed ki.
