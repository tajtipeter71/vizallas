export interface Station {
  id: number;
  code: string;
  river: string;
  name: string;
  country: string;
  is_lake: boolean;
  lat: number | null;
  lon: number | null;
  latest_date: string | null;
  latest_cm: number | null;
}

export interface Measurement {
  date: string;
  water_cm: number | null;
}

export interface MeasurementSeries {
  station: string;
  river: string;
  name: string;
  date_from: string;
  date_to: string;
  count: number;
  measurements: Measurement[];
}
