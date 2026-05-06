"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";

export default function NewInventoryPage() {
  const router = useRouter();
  const [period, setPeriod] = useState(new Date().getFullYear().toString());
  const [version, setVersion] = useState("6.0");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    const inv = await apiFetch<{ id: string }>("/v1/inventories", {
      method: "POST",
      body: { reporting_period: period, icec_version: version },
    });
    router.push(`/inventories/${inv.id}/upload`);
  }

  return (
    <div className="mx-auto max-w-xl px-4 py-8">
      <Card>
        <CardHeader>
          <CardTitle>New inventory</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-4">
            <div className="space-y-1">
              <label className="text-sm font-medium">Reporting period</label>
              <Input value={period} onChange={(e) => setPeriod(e.target.value)} required />
            </div>
            <div className="space-y-1">
              <label className="text-sm font-medium">ICEC version</label>
              <Input value={version} onChange={(e) => setVersion(e.target.value)} required />
            </div>
            <Button type="submit" disabled={busy}>
              {busy ? "Creating…" : "Create"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
