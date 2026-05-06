"use client";

import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

type Override = { id?: string; raw_letter: string; mapped_class: "Y" | "W" | "C" | "F"; note?: string };

export default function CabinMappingsAdmin() {
  const [items, setItems] = useState<Override[]>([]);
  const [letter, setLetter] = useState("");
  const [cls, setCls] = useState<Override["mapped_class"]>("Y");
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    try {
      setItems(await apiFetch("/v1/cabin-mappings"));
    } catch (e) {
      setError(e instanceof Error ? e.message : "fetch failed");
    }
  }

  useEffect(() => { refresh().catch(() => undefined); }, []);

  async function add() {
    if (!letter) return;
    await apiFetch("/v1/cabin-mappings", {
      method: "POST", body: { raw_letter: letter.toUpperCase(), mapped_class: cls },
    });
    setLetter("");
    refresh();
  }

  async function remove(id: string | undefined) {
    if (!id) return;
    await apiFetch(`/v1/cabin-mappings/${id}`, { method: "DELETE" });
    refresh();
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Cabin-letter overrides</h1>
      <p className="mt-2 text-sm text-slate-500">
        Per-agency overrides take precedence over the default IATA mapping. Use these when your
        airline conventions differ (e.g. <code>P</code> as First instead of Premium Economy).
      </p>

      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Add override</CardTitle>
          <CardDescription>Letter → class</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-2">
          <Input value={letter} onChange={(e) => setLetter(e.target.value.slice(0, 1).toUpperCase())} maxLength={1} placeholder="J" className="w-16" />
          <select value={cls} onChange={(e) => setCls(e.target.value as Override["mapped_class"])} className="h-9 rounded-md border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-700">
            {(["Y", "W", "C", "F"] as const).map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <Button onClick={add} disabled={!letter}>Add</Button>
        </CardContent>
      </Card>

      {error && <p className="mt-4 text-sm text-rose-600">{error}</p>}

      <Card className="mt-6">
        <CardHeader><CardTitle>Active overrides</CardTitle></CardHeader>
        <CardContent>
          {items.length === 0 ? (
            <p className="text-sm text-slate-500">No overrides — using ICEC defaults.</p>
          ) : (
            <ul className="divide-y divide-slate-200 dark:divide-slate-800">
              {items.map((it) => (
                <li key={it.id} className="flex items-center justify-between py-2 text-sm">
                  <span><Badge variant="outline">{it.raw_letter}</Badge> → <Badge>{it.mapped_class}</Badge></span>
                  <Button variant="ghost" size="sm" onClick={() => remove(it.id)}>Remove</Button>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
