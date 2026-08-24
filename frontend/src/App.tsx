import { useEffect, useMemo, useState } from "react";
import { fetchSeries, fetchStations } from "./api";
import ErrorBoundary from "./components/ErrorBoundary";
import StationList from "./components/StationList";
import StationMap from "./components/StationMap";
import WaterChart from "./components/WaterChart";
import type { MeasurementSeries, Station } from "./types";
import { PERIODS, downloadCsv, fromDate, levelColor } from "./util";

const DEFAULT_CODE = "442027"; // Budapest

export default function App() {
  const [stations, setStations] = useState<Station[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [periodKey, setPeriodKey] = useState<string>("1y");
  const [series, setSeries] = useState<MeasurementSeries | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const period = PERIODS.find((p) => p.key === periodKey) ?? PERIODS[1];
  const station = useMemo(
    () => stations.find((s) => s.code === selected) ?? null,
    [stations, selected],
  );

  // Állomások betöltése induláskor
  useEffect(() => {
    fetchStations()
      .then((list) => {
        setStations(list);
        setSelected(
          list.some((s) => s.code === DEFAULT_CODE) ? DEFAULT_CODE : list[0]?.code ?? null,
        );
      })
      .catch((e) => setError(String(e)));
  }, []);

  // Idősor betöltése a kiválasztott állomáshoz / periódushoz
  useEffect(() => {
    if (!selected || !station) return;
    const to = station.latest_date ?? new Date().toISOString().slice(0, 10);
    const from = fromDate(to, period);
    setLoading(true);
    setError(null);
    fetchSeries(selected, from, to)
      .then(setSeries)
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, [selected, periodKey, station]);

  return (
    <div className="app">
      <header className="topbar">
        <h1>💧 Vízállás – Duna &amp; Tisza</h1>
        <span className="subtitle">
          Magyarországi vízmércék napi adatai (2002–) · forrás: hydroinfo.hu
        </span>
      </header>

      {error && <div className="error">{error}</div>}

      <div className="layout">
        <aside className="sidebar">
          <StationList stations={stations} selected={selected} onSelect={setSelected} />
        </aside>

        <main className="content">
          {station && (
            <div className="detail-head">
              <div>
                <h2>
                  {station.name}
                  <span className="river-badge">{station.river}</span>
                  {station.country !== "HU" && (
                    <span className="country-badge">{station.country}</span>
                  )}
                </h2>
                {station.latest_cm !== null && (
                  <div className="latest" style={{ color: levelColor(station.latest_cm) }}>
                    {station.latest_cm} cm
                    <span className="latest-date"> · {station.latest_date}</span>
                  </div>
                )}
              </div>
              <div className="periods">
                {PERIODS.map((p) => (
                  <button
                    key={p.key}
                    className={`period-btn${p.key === periodKey ? " active" : ""}`}
                    onClick={() => setPeriodKey(p.key)}
                  >
                    {p.label}
                  </button>
                ))}
                <button
                  className="export-btn"
                  onClick={() => series && downloadCsv(series)}
                  disabled={!series || loading}
                  title="A megjelenített időszak letöltése CSV-ként"
                >
                  ⬇ Export
                </button>
              </div>
            </div>
          )}

          {/* A grafikon doboza mindig kirajzolva marad (a korábbi adattal),
              betöltés közben is – így a hely nem omlik össze, a térkép nem ugrál. */}
          {series ? (
            <>
              <WaterChart series={series} />
              <div className="chart-meta">
                {loading
                  ? "Frissítés…"
                  : `${series.count} nap · ${series.date_from} → ${series.date_to}`}
              </div>
            </>
          ) : (
            <div className="chart-wrap chart-placeholder">
              {loading ? "Betöltés…" : ""}
            </div>
          )}

          <ErrorBoundary
            fallback={<div className="map map-fallback">A térkép most nem tölthető be.</div>}
          >
            <StationMap stations={stations} selected={selected} onSelect={setSelected} />
          </ErrorBoundary>
        </main>
      </div>
    </div>
  );
}
