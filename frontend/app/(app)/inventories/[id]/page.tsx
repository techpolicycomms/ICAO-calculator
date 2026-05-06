"use client";

import Link from "next/link";
import { use, useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";
import { formatCo2, formatNumber } from "@/lib/utils";

type Inventory = {
  id: string;
  reporting_period: string;
  status: string;
  icec_version: string;
  total_co2_kg: number | null;
  flights_count: number | null;
  note: string | null;
  updated_at: string;
};

type FlightRow = {
  row: number;
  origin: string;
  destination: string;
  raw_cabin: string | null;
  mapped_cabin: "Y" | "W" | "C" | "F" | null;
  passengers: number;
  distance_km: number | null;
  co2_kg: number | null;
  warnings: string[];
  errors: string[];
};

export default function InventoryDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [inv, setInv] = useState<Inventory | null>(null);
  const [flights, setFlights] = useState<FlightRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<Inventory>(`/v1/inventories/${id}`)
      .then(setInv)
      .catch((e) => setError(e.message));
    apiFetch<{ items: FlightRow[] }>(`/v1/inventories/${id}/flights?limit=500`)
      .then((r) => setFlights(r.items))
      .catch(() => setFlights([]));
  }, [id]);

  if (error) return <div className="p-8 text-rose-600">{error}</div>;
  if (!inv) return <div className="p-8 text-slate-500">Loading…</div>;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">{inv.reporting_period}</h1>
          <p className="mt-1 flex items-center gap-2 text-sm text-slate-500">
            <Badge variant="outline">ICEC v{inv.icec_version} (4-cabin)</Badge>
            <Badge variant={inv.status === "computed" ? "success" : "outline"}>{inv.status}</Badge>
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" asChild>
            <Link href={`/inventories/${inv.id}/upload`}>Upload data</Link>
          </Button>
          <Button asChild>
            <Link href={`/inventories/${inv.id}/export`}>Export</Link>
          </Button>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <KpiCard title="Total CO₂" value={formatCo2(inv.total_co2_kg)} />
        <KpiCard title="Flights" value={formatNumber(inv.flights_count)} />
        <KpiCard title="Methodology" value="ICEC v6.0" />
      </div>

      <Card className="mt-8">
        <CardHeader>
          <CardTitle>Flights</CardTitle>
          <CardDescription>
            {flights.length === 0 ? "No flights yet — upload to get started." : `${flights.length} rows shown`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {flights.length === 0 ? null : (
            <div className="max-h-[60vh] overflow-auto">
              <table className="w-full text-xs">
                <thead className="sticky top-0 bg-white text-left text-slate-500 dark:bg-slate-950">
                  <tr>
                    <th>Row</th><th>O</th><th>D</th><th>Raw</th><th>Mapped</th><th>Pax</th><th>Dist (km)</th><th>CO₂ (kg)</th><th>Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {flights.map((f) => (
                    <tr key={f.row} className="border-t border-slate-200 dark:border-slate-800">
                      <td className="py-1">{f.row}</td>
                      <td className="font-mono">{f.origin}</td>
                      <td className="font-mono">{f.destination}</td>
                      <td>{f.raw_cabin}</td>
                      <td>{f.mapped_cabin ?? "—"}</td>
                      <td>{f.passengers}</td>
                      <td>{formatNumber(f.distance_km, 0)}</td>
                      <td>{formatNumber(f.co2_kg, 1)}</td>
                      <td>
                        {f.errors?.length ? (
                          <Badge variant="danger">{f.errors[0]}</Badge>
                        ) : f.warnings?.length ? (
                          <Badge variant="warning">{f.warnings.length}</Badge>
                        ) : (
                          <Badge variant="success">ok</Badge>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {inv.note && (
        <Card className="mt-6">
          <CardHeader><CardTitle>Notes</CardTitle></CardHeader>
          <CardContent className="text-sm">{inv.note}</CardContent>
        </Card>
      )}
    </div>
  );
}

function KpiCard({ title, value }: { title: string; value: string }) {
  return (
    <Card>
      <CardContent className="pt-6">
        <p className="text-sm text-slate-500">{title}</p>
        <p className="mt-2 text-3xl font-semibold tracking-tight">{value}</p>
      </CardContent>
    </Card>
  );
}
