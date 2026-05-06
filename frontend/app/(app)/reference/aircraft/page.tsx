"use client";

import { useEffect, useState } from "react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

type Aircraft = {
  iata: string; name: string;
  seats_y: number; seats_w: number; seats_c: number; seats_f: number;
  max_range_km: number;
};

export default function AircraftPage() {
  const [q, setQ] = useState("");
  const [items, setItems] = useState<Aircraft[]>([]);

  useEffect(() => {
    const t = setTimeout(() => {
      apiFetch<Aircraft[]>(`/v1/reference/aircraft?q=${encodeURIComponent(q)}&limit=200`).then(setItems).catch(() => undefined);
    }, 150);
    return () => clearTimeout(t);
  }, [q]);

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Aircraft catalogue</h1>
      <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search by IATA code or name…" className="mt-4" />
      <Card className="mt-4">
        <CardHeader><CardTitle>{items.length} results</CardTitle></CardHeader>
        <CardContent>
          <table className="w-full text-sm">
            <thead className="text-left text-slate-500"><tr>
              <th>IATA</th><th>Name</th><th>Y</th><th>W</th><th>C</th><th>F</th><th>Range (km)</th>
            </tr></thead>
            <tbody>
              {items.map((a) => (
                <tr key={a.iata} className="border-t border-slate-200 dark:border-slate-800">
                  <td className="py-1 font-mono">{a.iata}</td>
                  <td>{a.name}</td>
                  <td>{a.seats_y}</td>
                  <td>{a.seats_w}</td>
                  <td>{a.seats_c}</td>
                  <td>{a.seats_f}</td>
                  <td>{a.max_range_km.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
