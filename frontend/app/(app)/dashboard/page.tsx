"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatCo2, formatNumber } from "@/lib/utils";

type Inventory = {
  id: string;
  reporting_period: string;
  status: string;
  icec_version: string;
  total_co2_kg: number | null;
  flights_count: number | null;
  updated_at: string;
};

export default function Dashboard() {
  const { session } = useAuth();
  const [items, setItems] = useState<Inventory[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    apiFetch<Inventory[]>("/v1/inventories")
      .then(setItems)
      .catch((e) => setError(e.message));
  }, [session]);

  const total = items.reduce((acc, it) => acc + (it.total_co2_kg ?? 0), 0);
  const flights = items.reduce((acc, it) => acc + (it.flights_count ?? 0), 0);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>
          <p className="text-sm text-slate-500">Per-agency overview · ICEC v6.0</p>
        </div>
        <Button asChild>
          <Link href="/inventories/new">+ New inventory</Link>
        </Button>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <KpiCard title="Total CO₂" value={formatCo2(total)} />
        <KpiCard title="Flights" value={formatNumber(flights)} />
        <KpiCard title="Inventories" value={formatNumber(items.length)} />
      </div>

      <Card className="mt-8">
        <CardHeader>
          <CardTitle>Recent inventories</CardTitle>
          <CardDescription>{error ?? "Click an inventory to open it"}</CardDescription>
        </CardHeader>
        <CardContent>
          {items.length === 0 ? (
            <p className="text-sm text-slate-500">No inventories yet. Create one to get started.</p>
          ) : (
            <ul className="divide-y divide-slate-200 dark:divide-slate-800">
              {items.map((it) => (
                <li key={it.id} className="flex items-center justify-between py-3">
                  <Link href={`/inventories/${it.id}`} className="font-medium hover:underline">
                    {it.reporting_period}
                  </Link>
                  <div className="flex items-center gap-3 text-sm text-slate-500">
                    <Badge variant={it.status === "computed" ? "success" : "outline"}>
                      {it.status}
                    </Badge>
                    <span>{formatCo2(it.total_co2_kg)}</span>
                    <span>{formatNumber(it.flights_count)} flights</span>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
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
