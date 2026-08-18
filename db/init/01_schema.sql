-- Vízállás alkalmazás – adatbázis séma
-- Fut a Postgres konténer első indításakor (docker-entrypoint-initdb.d).

CREATE TABLE IF NOT EXISTS stations (
    id          SERIAL PRIMARY KEY,
    code        TEXT    NOT NULL UNIQUE,        -- pl. '442502'
    file_name   TEXT    NOT NULL,               -- pl. 'tb442502.htm'
    river       TEXT    NOT NULL,               -- 'Duna' | 'Tisza' | 'Balaton' | ...
    name        TEXT    NOT NULL,               -- 'Nagybajcs'
    country     TEXT    NOT NULL DEFAULT 'HU',  -- HU / AT / DE / SK / RS
    is_lake     BOOLEAN NOT NULL DEFAULT FALSE, -- tó-e (Balaton, Velencei, Fertő)
    sort_order  INT     NOT NULL DEFAULT 0,     -- megjelenítési sorrend (folyásirány szerint)
    lat         DOUBLE PRECISION,               -- településközpont (OSM Nominatim)
    lon         DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS measurements (
    station_id  INT  NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    measured_on DATE NOT NULL,                  -- napi érték (06 GMT)
    water_cm    INT,                            -- vízállás cm; LEHET NEGATÍV; NULL = nincs mérés
    PRIMARY KEY (station_id, measured_on)       -- egyben az idősoros lekérdezés indexe is
);

-- Keresztállomás, dátum-alapú lekérdezésekhez (pl. "adott napon minden állomás")
CREATE INDEX IF NOT EXISTS idx_measurements_date ON measurements (measured_on);
