import type { MeasurementSeries, Station } from "./types";

// Éles és dev: relatív /api (nginx, ill. Vite proxy kezeli).
const BASE = import.meta.env.VITE_API_BASE ?? "/api";

async function get<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { signal });
  if (!res.ok) {
    throw new Error(`API hiba (${res.status}): ${path}`);
  }
  return res.json() as Promise<T>;
}

export function fetchStations(): Promise<Station[]> {
  return get<Station[]>("/stations");
}

export function fetchSeries(
  code: string,
  from?: string,
  to?: string,
  signal?: AbortSignal,
): Promise<MeasurementSeries> {
  const params = new URLSearchParams();
  if (from) params.set("from", from);
  if (to) params.set("to", to);
  const qs = params.toString();
  return get<MeasurementSeries>(`/stations/${code}/measurements${qs ? `?${qs}` : ""}`, signal);
}
