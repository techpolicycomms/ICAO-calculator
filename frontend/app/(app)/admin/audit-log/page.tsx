"use client";

import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";

type Entry = {
  id: string;
  action: string;
  entity_type: string;
  entity_id: string | null;
  user_id: string | null;
  created_at: string;
};

export default function AuditLog() {
  const [items, setItems] = useState<Entry[]>([]);

  useEffect(() => {
    apiFetch<{ items: Entry[] }>("/v1/admin/audit-log").then((r) => setItems(r.items)).catch(() => undefined);
  }, []);

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Audit log</h1>
      <Card className="mt-6">
        <CardHeader><CardTitle>{items.length} events</CardTitle></CardHeader>
        <CardContent>
          {items.length === 0 ? <p className="text-sm text-slate-500">No audit events yet.</p> : (
            <table className="w-full text-xs">
              <thead className="text-left text-slate-500"><tr><th>Time</th><th>Action</th><th>Entity</th><th>User</th></tr></thead>
              <tbody>
                {items.map((e) => (
                  <tr key={e.id} className="border-t border-slate-200 dark:border-slate-800">
                    <td className="py-1">{new Date(e.created_at).toLocaleString()}</td>
                    <td><Badge variant="outline">{e.action}</Badge></td>
                    <td>{e.entity_type} {e.entity_id ? `· ${e.entity_id.slice(0, 8)}…` : ""}</td>
                    <td>{e.user_id ? e.user_id.slice(0, 8) + "…" : "—"}</td>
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
