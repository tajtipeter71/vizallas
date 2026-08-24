import type { MeasurementSeries } from "./types";

export const FIRST_DATA_DATE = "2002-01-01";

export interface Period {
  key: string;
  label: string;
  days: number | "all";
}

export const PERIODS: Period[] = [
  { key: "1m", label: "1 hónap", days: 30 },
  { key: "1y", label: "1 év", days: 365 },
  { key: "5y", label: "5 év", days: 365 * 5 },
  { key: "all", label: "Teljes", days: "all" },
];

/** A kezdő dátum kiszámítása a végdátumhoz és a periódushoz. */
export function fromDate(to: string, period: Period): string {
  if (period.days === "all") return FIRST_DATA_DATE;
  const d = new Date(to);
  d.setDate(d.getDate() - period.days);
  return d.toISOString().slice(0, 10);
}

/** cm érték színe: kék árnyalat, negatívnál barnás – csak vizuális segítség. */
export function levelColor(cm: number | null): string {
  if (cm === null) return "#9ca3af";
  if (cm < 0) return "#b45309"; // barnás – alacsony
  if (cm < 200) return "#0ea5e9";
  if (cm < 500) return "#0284c7";
  return "#1e3a8a"; // sötétkék – magas
}

export function formatDateHu(iso: string): string {
  return iso.replaceAll("-", ". ") + ".";
}

/** A megjelenített idősort CSV szöveggé alakítja (Excel-barát: BOM + ; elválasztó). */
export function seriesToCsv(series: MeasurementSeries): string {
  const sep = ";";
  const header = ["Datum", "Vizallas_cm"].join(sep);
  const lines = series.measurements.map((m) =>
    [m.date, m.water_cm ?? ""].join(sep),
  );
  const BOM = "﻿";
  return BOM + [header, ...lines].join("\r\n") + "\r\n";
}

/** Letölti a kiválasztott állomás + időszak idősorát CSV-ként. */
export function downloadCsv(series: MeasurementSeries): void {
  const csv = seriesToCsv(series);
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const safeName = series.name.replace(/\s+/g, "_");
  const a = document.createElement("a");
  a.href = url;
  a.download = `vizallas_${series.station}_${safeName}_${series.date_from}_${series.date_to}.csv`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
