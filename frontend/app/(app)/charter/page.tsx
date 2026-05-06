"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { formatCo2, formatNumber } from "@/lib/utils";

type Result = { mode: string; total_co2_kg: number; total_fuel_kg: number; per_pax_co2_kg?: number; distance_km?: number };

export default function CharterPage() {
  const [mode, setMode] = useState<"aircraft" | "passenger" | "fuel">("aircraft");
  const [aircraft, setAircraft] = useState("333");
  const [origin, setOrigin] = useState("JFK");
  const [destination, setDestination] = useState("LHR");
  const [loadFactor, setLoadFactor] = useState(0.7);
  const [quantity, setQuantity] = useState(1000);
  const [unit, setUnit] = useState<"kg" | "L" | "gal">("kg");
  const [fuelType, setFuelType] = useState<"jet_a1" | "jet_a" | "jp8" | "saf_blend">("jet_a1");
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setBusy(true);
    setError(null);
    try {
      let body: unknown;
      if (mode === "aircraft") body = { aircraft_iata: aircraft, origin, destination };
      else if (mode === "passenger") body = { aircraft_iata: aircraft, origin, destination, load_factor: loadFactor };
      else body = { quantity, unit, fuel_type: fuelType };
      setResult(await apiFetch<Result>(`/v1/calc/charter/${mode}`, { method: "POST", body }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Calc failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-8 space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Charter & user-defined</h1>
        <p className="mt-2 text-sm text-slate-500">
          Whole-flight, per-passenger, or fuel-uplift modes — the last is for agencies with
          humanitarian flight-data (e.g. WFP) where ICEC's scheduled routes don't apply.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Mode</CardTitle>
          <CardDescription>Pick the mode that matches your data</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            {(["aircraft", "passenger", "fuel"] as const).map((m) => (
              <Button key={m} variant={mode === m ? "default" : "outline"} size="sm" onClick={() => { setMode(m); setResult(null); }}>
                {m}
              </Button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Inputs</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          {mode !== "fuel" && (
            <div className="grid grid-cols-3 gap-3">
              <Field label="Aircraft IATA"><Input value={aircraft} onChange={(e) => setAircraft(e.target.value.toUpperCase())} /></Field>
              <Field label="Origin"><Input value={origin} onChange={(e) => setOrigin(e.target.value.toUpperCase())} /></Field>
              <Field label="Destination"><Input value={destination} onChange={(e) => setDestination(e.target.value.toUpperCase())} /></Field>
            </div>
          )}
          {mode === "passenger" && (
            <Field label="Load factor (0-1)">
              <Input type="number" step="0.05" min={0.05} max={1} value={loadFactor} onChange={(e) => setLoadFactor(Number(e.target.value))} />
            </Field>
          )}
          {mode === "fuel" && (
            <div className="grid grid-cols-3 gap-3">
              <Field label="Quantity">
                <Input type="number" min={1} value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} />
              </Field>
              <Field label="Unit">
                <select value={unit} onChange={(e) => setUnit(e.target.value as typeof unit)} className="h-9 w-full rounded-md border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-700">
                  {["kg", "L", "gal"].map((u) => <option key={u}>{u}</option>)}
                </select>
              </Field>
              <Field label="Fuel type">
                <select value={fuelType} onChange={(e) => setFuelType(e.target.value as typeof fuelType)} className="h-9 w-full rounded-md border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-700">
                  <option value="jet_a1">Jet A-1</option>
                  <option value="jet_a">Jet A</option>
                  <option value="jp8">JP-8</option>
                  <option value="saf_blend">SAF blend (30%)</option>
                </select>
              </Field>
            </div>
          )}
          <Button onClick={run} disabled={busy}>{busy ? "Computing…" : "Compute"}</Button>
        </CardContent>
      </Card>

      {error && <p className="text-rose-600">{error}</p>}

      {result && (
        <Card>
          <CardHeader><CardTitle>Result</CardTitle></CardHeader>
          <CardContent>
            <dl className="grid grid-cols-[12rem_1fr] gap-y-1 text-sm">
              <dt className="text-slate-500">Mode</dt><dd>{result.mode}</dd>
              <dt className="text-slate-500">Total CO₂</dt><dd>{formatCo2(result.total_co2_kg)}</dd>
              <dt className="text-slate-500">Total fuel</dt><dd>{formatNumber(result.total_fuel_kg, 1)} kg</dd>
              {result.distance_km != null && (<><dt className="text-slate-500">Distance</dt><dd>{formatNumber(result.distance_km, 0)} km</dd></>)}
              {result.per_pax_co2_kg != null && (<><dt className="text-slate-500">Per pax</dt><dd>{formatCo2(result.per_pax_co2_kg)}</dd></>)}
            </dl>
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
