"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";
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

export default function InventoriesPage() {
  const [items, setItems] = useState<Inventory[]>([]);
  const [filter, setFilter] = useState<string>("");

  useEffect(() => {
    apiFetch<Inventory[]>("/v1/inventories").then(setItems).catch(() => setItems([]));
  }, []);

  const filtered = items.filter((it) => it.reporting_period.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex items-end justify-between">
        <h1 className="text-3xl font-semibold tracking-tight">Inventories</h1>
        <Button asChild>
          <Link href="/inventories/new">+ New inventory</Link>
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All inventories</CardTitle>
          <input
            type="text"
            placeholder="Filter by period…"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="mt-2 h-9 w-full rounded-md border border-slate-300 bg-transparent px-3 text-sm dark:border-slate-700"
          />
        </CardHeader>
        <CardContent>
          {filtered.length === 0 ? (
            <p className="text-sm text-slate-500">No inventories match.</p>
          ) : (
            <table className="w-full text-sm">
              <thead className="text-left text-slate-500">
                <tr>
                  <th className="py-2">Period</th>
                  <th>Status</th>
                  <th>Version</th>
                  <th>CO₂</th>
                  <th>Flights</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((it) => (
                  <tr key={it.id} className="border-t border-slate-200 dark:border-slate-800">
                    <td className="py-2">
                      <Link href={`/inventories/${it.id}`} className="font-medium hover:underline">
                        {it.reporting_period}
                      </Link>
                    </td>
                    <td><Badge variant={it.status === "computed" ? "success" : "outline"}>{it.status}</Badge></td>
                    <td>{it.icec_version}</td>
                    <td>{formatCo2(it.total_co2_kg)}</td>
                    <td>{formatNumber(it.flights_count)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
