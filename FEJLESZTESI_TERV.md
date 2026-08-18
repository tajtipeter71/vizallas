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

Nagyságrend: ~35 állomás × 24 év × 365 nap ≈ 300 ezer mérés → PostgreSQL-nek triviális.

## Adatforrás

- Állomáslista: a `select` mezőből (fájlnév → állomáskód, folyó, név).
- Archív mérés: `https://www.hydroinfo.hu/Html/archivum/tb{ÉV}/{fájlnév}`
  - Pl. `https://www.hydroinfo.hu/Html/archivum/tb2002/tb442502.htm`
  - Válasz: `<pre>` blokk, 31 napi sor × 12 havi oszlop, cm. A `-` üres cella.
  - Min./Átlag/Max. sorok és éves összesítő → ellenőrzésre használható, nem tároljuk.

## Fejlesztési fázisok

Minden fázis végén **megállunk és státuszt nézünk**.

### Fázis 0 – Alapok ✅ (jelen lépés)
- Fejlesztési terv, `CLAUDE.md`, repo-struktúra
- `docker-compose.yml` (Postgres + Adminer), `.gitignore`

### Fázis 1 – Adatbázis séma + törzsadat
- `stations` és `measurements` táblák (init SQL)
- 35 mérőállomás seed-elése (folyó, név, kód, ország, tó-flag)
- Indexek (station_id + measured_on)

### Fázis 2 – Adatbetöltő (ingest)
- Python letöltő + HTML parser
- Duna + Tisza állomások, 2002–2025 évek
- Idempotens upsert (újrafuttatható), hibatűrés (hiányzó év/cella)
- Ellenőrzés: betöltött Min/Max vs. forrás összesítő

### Fázis 3 – API
- FastAPI végpontok:
  - `GET /stations` – állomások listája (szűrhető folyóra)
  - `GET /stations/{code}/measurements?from=&to=` – idősor
  - `GET /stations/{code}/latest` – legfrissebb érték
  - `GET /health`
- CORS a frontendhez, OpenAPI dokumentáció `/docs`-on

### Fázis 4 – Frontend
- Állomáslista/kereső (folyó szerint csoportosítva)
- Kiválasztott állomás idősor-grafikonja (év/időszak választóval)
- Térkép az állomásokkal (opcionális, ha van koordináta)

### Fázis 5 – Integráció + finomítás
- Teljes docker-compose (db + api + frontend) egy paranccsal
- README, üzemeltetési leírás
- Opcionális: napi automatikus frissítés (aktuális évi adatok)

## Nyitott kérdések / későbbi bővítés
- Állomás-koordináták (térképhez) – a forrás nem adja, külön kell hozzárendelni.
- Aktuális (nem archív) napi adatok friss forrása.
- Balaton/Velencei/Fertő tavak: első körön kívül, de a séma kezeli.
