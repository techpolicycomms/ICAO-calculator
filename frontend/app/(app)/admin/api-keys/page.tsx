"use client";

import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

type Key = { id: string; name: string; prefix: string; scope: string; expires_at: string | null };

export default function ApiKeysAdmin() {
  const [items, setItems] = useState<Key[]>([]);
  const [name, setName] = useState("");
  const [shown, setShown] = useState<string | null>(null);

  async function refresh() {
    setItems(await apiFetch<Key[]>("/v1/admin/api-keys"));
  }
  useEffect(() => { refresh().catch(() => undefined); }, []);

  async function issue() {
    const r = await apiFetch<{ api_key: string }>("/v1/admin/api-keys", {
      method: "POST", body: { name, scope: "read" },
    });
    setShown(r.api_key);
    setName("");
    refresh();
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">API keys</h1>
      {shown && (
        <Card className="mt-4 border-amber-300/60 bg-amber-50 dark:border-amber-500/30 dark:bg-amber-950/30">
          <CardHeader><CardTitle className="text-base">Copy this key now — it won't be shown again</CardTitle></CardHeader>
          <CardContent><code className="break-all text-xs">{shown}</code></CardContent>
        </Card>
      )}
      <Card className="mt-6">
        <CardHeader><CardTitle>Issue new key</CardTitle></CardHeader>
        <CardContent className="flex gap-2">
          <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Description" />
          <Button onClick={issue} disabled={!name}>Issue</Button>
        </CardContent>
      </Card>
      <Card className="mt-6">
        <CardHeader><CardTitle>Existing keys</CardTitle></CardHeader>
        <CardContent>
          {items.length === 0 ? <p className="text-sm text-slate-500">No keys.</p> : (
            <table className="w-full text-sm">
              <thead className="text-left text-slate-500"><tr><th>Name</th><th>Prefix</th><th>Scope</th></tr></thead>
              <tbody>
                {items.map((k) => (
                  <tr key={k.id} className="border-t border-slate-200 dark:border-slate-800">
                    <td className="py-1">{k.name}</td>
                    <td className="font-mono">{k.prefix}…</td>
                    <td>{k.scope}</td>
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
