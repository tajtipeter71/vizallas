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
  const [result, setResult] = useState<{
    code: string;
    periodKey: string;
    series?: MeasurementSeries;
    error?: string;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const period = PERIODS.find((p) => p.key === periodKey) ?? PERIODS[1];
  const station = useMemo(
    () => stations.find((s) => s.code === selected) ?? null,
    [stations, selected],
  );
  const currentResult = result?.code === selected && result.periodKey === periodKey ? result : null;
  const series = currentResult?.series;
  const loading = station !== null && currentResult === null;
  const visibleError = error ?? currentResult?.error;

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
    const controller = new AbortController();
    setResult(null);
    fetchSeries(selected, from, to, controller.signal)
      .then((series) => {
        if (!controller.signal.aborted) setResult({ code: selected, periodKey, series });
      })
      .catch((e) => {
        if (!controller.signal.aborted) setResult({ code: selected, periodKey, error: String(e) });
      });
    return () => controller.abort();
  }, [selected, periodKey, period, station]);

  return (
    <div className="app">
      <header className="topbar">
        <h1>💧 Vízállás – Duna &amp; Tisza</h1>
        <span className="subtitle">
          Magyarországi vízmércék napi adatai (2002–) · forrás: hydroinfo.hu
        </span>
      </header>

      {visibleError && <div className="error">{visibleError}</div>}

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
                  disabled={!series}
                  title="A megjelenített időszak letöltése CSV-ként"
                >
                  ⬇ Export
                </button>
              </div>
            </div>
          )}

          {series ? <WaterChart series={series} /> : (
            <div className="chart-wrap chart-placeholder">
              {loading ? "Betöltés…" : ""}
            </div>
          )}
          <div className="chart-meta">
            {series ? `${series.count} nap · ${series.date_from} → ${series.date_to}` : "\u00a0"}
          </div>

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
