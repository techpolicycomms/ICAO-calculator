"use client";

import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { formatCo2, formatNumber } from "@/lib/utils";

type Cabin = "Y" | "W" | "C" | "F";

type RouteResult = {
  origin: string;
  destination: string;
  distance_km: number;
  cabin: Cabin;
  passengers: number;
  co2_kg: number;
  co2_low_kg: number;
  co2_high_kg: number;
  methodology: string;
  warnings: string[];
  aircraft_breakdown: { aircraft: string; name: string; weekly_frequency: number; co2_per_pax_kg: number }[];
};

export default function QuickCalcPage() {
  const [origin, setOrigin] = useState("JFK");
  const [destination, setDestination] = useState("LHR");
  const [cabin, setCabin] = useState<Cabin>("Y");
  const [passengers, setPassengers] = useState(1);
  const [result, setResult] = useState<RouteResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setBusy(true);
    setError(null);
    try {
      const r = await apiFetch<RouteResult>("/v1/calc/route", {
        method: "POST", body: { origin, destination, cabin, passengers },
      });
      setResult(r);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Calc failed");
      setResult(null);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-8 space-y-6">
      <h1 className="text-3xl font-semibold tracking-tight">Quick calc</h1>
      <Card>
        <CardHeader><CardTitle>Single route</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-4 gap-3">
            <Field label="Origin"><Input value={origin} onChange={(e) => setOrigin(e.target.value.toUpperCase())} /></Field>
            <Field label="Destination"><Input value={destination} onChange={(e) => setDestination(e.target.value.toUpperCase())} /></Field>
            <Field label="Cabin">
              <select value={cabin} onChange={(e) => setCabin(e.target.value as Cabin)} className="h-9 rounded-md border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-700">
                {(["Y", "W", "C", "F"] as const).map((c) => <option key={c}>{c}</option>)}
              </select>
            </Field>
            <Field label="Passengers"><Input type="number" min={1} value={passengers} onChange={(e) => setPassengers(Number(e.target.value))} /></Field>
          </div>
          <Button onClick={run} disabled={busy} className="mt-4">{busy ? "Computing…" : "Compute"}</Button>
        </CardContent>
      </Card>

      {error && <p className="text-rose-600">{error}</p>}

      {result && (
        <Card>
          <CardHeader>
            <CardTitle>Result</CardTitle>
            <CardDescription>{result.warnings?.join(" · ") || `Methodology: ${result.methodology}`}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <dl className="grid grid-cols-[12rem_1fr] gap-y-1 text-sm">
              <dt className="text-slate-500">Total CO₂</dt><dd className="text-lg font-semibold">{formatCo2(result.co2_kg)}</dd>
              <dt className="text-slate-500">Scenario range</dt><dd>{formatCo2(result.co2_low_kg)} — {formatCo2(result.co2_high_kg)}</dd>
              <dt className="text-slate-500">Distance</dt><dd>{formatNumber(result.distance_km, 0)} km</dd>
              <dt className="text-slate-500">Cabin</dt><dd><Badge>{result.cabin}</Badge></dd>
            </dl>
            {result.aircraft_breakdown.length > 0 && (
              <div>
                <p className="mb-1 text-sm font-medium">Aircraft mix</p>
                <table className="w-full text-xs">
                  <thead className="text-left text-slate-500"><tr><th>IATA</th><th>Name</th><th>Weekly freq</th><th>CO₂ / pax</th></tr></thead>
                  <tbody>
                    {result.aircraft_breakdown.map((a) => (
                      <tr key={a.aircraft} className="border-t border-slate-200 dark:border-slate-800">
                        <td className="py-1 font-mono">{a.aircraft}</td>
                        <td>{a.name}</td>
                        <td>{a.weekly_frequency}</td>
                        <td>{formatNumber(a.co2_per_pax_kg, 1)} kg</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="flex flex-col gap-1 text-sm">
      <span className="text-slate-500">{label}</span>
      {children}
    </label>
  );
}
