"use client";

import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export type SeriesPoint = {
  year: number | string;
  v5: number;
  v6: number;
};

type Props = {
  data: SeriesPoint[];
  /** Year (matching the X-axis) where the methodology officially flips. */
  transitionAt: number | string;
};

export function TransitionChart({ data, transitionAt }: Props) {
  return (
    <div className="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 12, right: 12, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" className="stroke-slate-200 dark:stroke-slate-800" />
          <XAxis dataKey="year" tickLine={false} axisLine={false} />
          <YAxis tickLine={false} axisLine={false} width={60} tickFormatter={(v) => `${(v / 1000).toFixed(0)}t`} />
          <Tooltip formatter={(v: number) => `${(v / 1000).toFixed(2)} t CO₂`} />
          <Legend />
          <ReferenceLine
            x={transitionAt}
            stroke="currentColor"
            strokeDasharray="4 4"
            label={{ value: "Methodology change", position: "top", fontSize: 11 }}
          />
          <Line type="monotone" dataKey="v5" name="2-cabin (legacy)" stroke="#94a3b8" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="v6" name="4-cabin (v6)" stroke="#0ea5e9" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
