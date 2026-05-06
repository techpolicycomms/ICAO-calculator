"use client";

import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

type Hook = { id: string; url: string; events: string[]; active: boolean };

export default function WebhooksAdmin() {
  const [items, setItems] = useState<Hook[]>([]);
  const [url, setUrl] = useState("");
  async function refresh() { setItems(await apiFetch<Hook[]>("/v1/admin/webhooks")); }
  useEffect(() => { refresh().catch(() => undefined); }, []);

  async function add() {
    await apiFetch("/v1/admin/webhooks", {
      method: "POST", body: { url, events: ["inventory.computed"] },
    });
    setUrl("");
    refresh();
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Webhooks</h1>
      <Card className="mt-6">
        <CardHeader><CardTitle>Add webhook</CardTitle></CardHeader>
        <CardContent className="flex gap-2">
          <Input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://example.org/icec-hook" />
          <Button onClick={add} disabled={!url}>Add</Button>
        </CardContent>
      </Card>
      <Card className="mt-6">
        <CardHeader><CardTitle>Configured</CardTitle></CardHeader>
        <CardContent>
          {items.length === 0 ? <p className="text-sm text-slate-500">No webhooks.</p> : (
            <ul className="space-y-2 text-sm">
              {items.map((h) => (
                <li key={h.id} className="rounded-md border border-slate-200 p-3 dark:border-slate-800">
                  <code className="break-all">{h.url}</code>
                  <p className="mt-1 text-xs text-slate-500">{h.events.join(", ")} · {h.active ? "active" : "paused"}</p>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
