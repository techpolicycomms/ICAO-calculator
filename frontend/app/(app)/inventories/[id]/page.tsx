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

export default function InventoryDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [inv, setInv] = useState<Inventory | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<Inventory>(`/v1/inventories/${id}`)
      .then(setInv)
      .catch((e) => setError(e.message));
  }, [id]);

  if (error) return <div className="p-8 text-rose-600">{error}</div>;
  if (!inv) return <div className="p-8 text-slate-500">Loading…</div>;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">{inv.reporting_period}</h1>
          <p className="text-sm text-slate-500">
            <Badge variant="outline">ICEC v{inv.icec_version} (4-cabin methodology)</Badge>{" "}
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
          <CardTitle>Notes</CardTitle>
          <CardDescription>{inv.note ?? "—"}</CardDescription>
        </CardHeader>
        <CardContent />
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
