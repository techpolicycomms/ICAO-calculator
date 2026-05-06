"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function BaselineSettings() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Baseline & targets</h1>
      <Card className="mt-6">
        <CardHeader><CardTitle>Per-agency configuration</CardTitle></CardHeader>
        <CardContent className="text-sm text-slate-600 dark:text-slate-400">
          Wire-up to <code>/v1/agencies/me</code> lands in Phase 8. The default baseline year for
          a new agency is the year of first inventory.
        </CardContent>
      </Card>
    </div>
  );
}
