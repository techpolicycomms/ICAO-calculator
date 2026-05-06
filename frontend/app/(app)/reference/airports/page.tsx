"use client";

import { useEffect, useMemo, useState } from "react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

type Airport = {
  iata: string; name: string; city: string; country: string; lat: number; lon: number;
};

export default function AirportsPage() {
  const [q, setQ] = useState("");
  const [items, setItems] = useState<Airport[]>([]);

  useEffect(() => {
    const ctrl = new AbortController();
    const t = setTimeout(() => {
      apiFetch<Airport[]>(`/v1/reference/airports?q=${encodeURIComponent(q)}&limit=200`, { signal: ctrl.signal })
        .then(setItems)
        .catch(() => undefined);
    }, 150);
    return () => { ctrl.abort(); clearTimeout(t); };
  }, [q]);

  const visible = useMemo(() => items.slice(0, 200), [items]);

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Airport directory</h1>
      <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search IATA, city, country, airport name…" className="mt-4" />
      <Card className="mt-4">
        <CardHeader><CardTitle>{visible.length} results</CardTitle></CardHeader>
        <CardContent>
          <table className="w-full text-sm">
            <thead className="text-left text-slate-500"><tr><th>IATA</th><th>Name</th><th>City</th><th>Country</th></tr></thead>
            <tbody>
              {visible.map((a) => (
                <tr key={a.iata} className="border-t border-slate-200 dark:border-slate-800">
                  <td className="py-1 font-mono">{a.iata}</td>
                  <td>{a.name}</td>
                  <td>{a.city}</td>
                  <td>{a.country}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
