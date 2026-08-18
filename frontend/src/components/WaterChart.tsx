import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { MeasurementSeries } from "../types";

interface Props {
  series: MeasurementSeries;
}

function tickDate(iso: string): string {
  // Rövid: ÉÉÉÉ.HH vagy HH.NN a tartománytól függően – itt ÉÉÉÉ.HH
  return iso.slice(0, 7).replace("-", ".");
}

export default function WaterChart({ series }: Props) {
  const data = series.measurements.map((m) => ({
    date: m.date,
    cm: m.water_cm,
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height={360}>
        <LineChart data={data} margin={{ top: 8, right: 16, bottom: 4, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis
            dataKey="date"
            tickFormatter={tickDate}
            minTickGap={48}
            tick={{ fontSize: 12 }}
          />
          <YAxis
            width={56}
            tick={{ fontSize: 12 }}
            label={{ value: "cm", angle: -90, position: "insideLeft", fontSize: 12 }}
          />
          <ReferenceLine y={0} stroke="#9ca3af" strokeDasharray="4 4" />
          <Tooltip
            formatter={(v: number) => [`${v} cm`, "Vízállás"]}
            labelFormatter={(l: string) => l}
          />
          <Line
            type="monotone"
            dataKey="cm"
            stroke="#0284c7"
            strokeWidth={1.5}
            dot={false}
            connectNulls={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
