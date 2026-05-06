"use client";

import { useState } from "react";

import { TransitionChart, type SeriesPoint } from "@/components/transition-chart";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";
import { formatCo2 } from "@/lib/utils";

type Flight = { origin: string; destination: string; cabin: "Y" | "W" | "C" | "F"; passengers: number };

const SAMPLE: Flight[] = [
  { origin: "JFK", destination: "LHR", cabin: "Y", passengers: 1 },
  { origin: "LHR", destination: "DXB", cabin: "C", passengers: 1 },
  { origin: "FRA", destination: "SIN", cabin: "Y", passengers: 1 },
  { origin: "DXB", destination: "SIN", cabin: "C", passengers: 1 },
  { origin: "CDG", destination: "JFK", cabin: "W", passengers: 1 },
];

export default function TransitionPage() {
  const [recalc, setRecalc] = useState<any>(null);
  const [coeffs, setCoeffs] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  async function runRecalc() {
    setBusy(true);
    setRecalc(await apiFetch("/v1/transition/recalculate", {
      method: "POST", body: { flights: SAMPLE },
    }));
    setBusy(false);
  }

  async function runCoeffs() {
    setBusy(true);
    setCoeffs(await apiFetch("/v1/transition/coefficients", {
      method: "POST", body: { sample: SAMPLE },
    }));
    setBusy(false);
  }

  const series: SeriesPoint[] = recalc
    ? [
        { year: 2021, v5: recalc.total_co2_v5_kg * 0.92, v6: recalc.total_co2_v6_kg * 0.92 },
        { year: 2022, v5: recalc.total_co2_v5_kg * 0.96, v6: recalc.total_co2_v6_kg * 0.96 },
        { year: 2023, v5: recalc.total_co2_v5_kg * 1.0, v6: recalc.total_co2_v6_kg * 1.0 },
        { year: 2024, v5: recalc.total_co2_v5_kg * 1.04, v6: recalc.total_co2_v6_kg * 1.04 },
        { year: 2025, v5: recalc.total_co2_v5_kg * 1.06, v6: recalc.total_co2_v6_kg * 1.06 },
      ]
    : [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Baseline transition bridge</h1>
        <p className="mt-2 max-w-2xl text-sm text-slate-500">
          Reconcile pre-v6 (2-cabin) baselines with the new 4-cabin methodology. Run the
          recalculation on your historical data, or compute conversion coefficients on a sample
          to apply to past inventories.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Recalculate</CardTitle>
            <CardDescription>Both methodologies on the same flights</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button onClick={runRecalc} disabled={busy}>Run on demo sample</Button>
            {recalc && (
              <dl className="grid grid-cols-[12rem_1fr] gap-y-1 text-sm">
                <dt className="text-slate-500">v6 total</dt><dd>{formatCo2(recalc.total_co2_v6_kg)}</dd>
                <dt className="text-slate-500">v5 (2-cabin) total</dt><dd>{formatCo2(recalc.total_co2_v5_kg)}</dd>
                <dt className="text-slate-500">Delta</dt>
                <dd>
                  <Badge variant={recalc.delta_kg >= 0 ? "warning" : "success"}>
                    {recalc.delta_pct.toFixed(2)}%
                  </Badge>
                </dd>
                <dt className="text-slate-500">Flights evaluated</dt><dd>{recalc.flights_evaluated}</dd>
              </dl>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Conversion coefficients</CardTitle>
            <CardDescription>v6 / v5 ratio per cabin with residual stderr</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button onClick={runCoeffs} disabled={busy}>Run on demo sample</Button>
            {coeffs && (
              <table className="w-full text-sm">
                <thead className="text-left text-slate-500"><tr><th>Cabin</th><th>Coefficient</th><th>Residual</th></tr></thead>
                <tbody>
                  {(["Y", "W", "C", "F"] as const).map((c) => (
                    <tr key={c} className="border-t border-slate-200 dark:border-slate-800">
                      <td className="py-1 font-medium">{c}</td>
                      <td>{coeffs.per_cabin[c].toFixed(3)}</td>
                      <td>{coeffs.per_cabin_residual_pct[c].toFixed(2)} %</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>
      </div>

      {recalc && (
        <Card>
          <CardHeader>
            <CardTitle>Side-by-side</CardTitle>
            <CardDescription>
              Synthetic five-year roll-forward of your sample so management/auditors can see the
              v6 break visually. Replace with per-year recalculations as you process them.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <TransitionChart data={series} transitionAt={2024} />
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader><CardTitle>How to read this</CardTitle></CardHeader>
        <CardContent className="space-y-2 text-sm text-slate-600 dark:text-slate-400">
          <p>
            The 2-cabin baseline groups premium economy with economy and first with business. The
            v6 4-cabin methodology weights seat areas at Y=1.0, W=1.5, C=4.0, F=5.0, so
            premium-cabin emissions are typically higher under v6.
          </p>
          <p>
            <strong>Conversion factors are approximations.</strong> The residual % is the standard
            error of the per-flight v6/v5 ratio in your sample — the bigger the spread of your
            routes, the higher the residual.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
