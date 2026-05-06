import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function Landing() {
  return (
    <div className="mx-auto max-w-3xl px-6 py-16">
      <p className="text-xs uppercase tracking-widest text-slate-500">Open source · AGPL-3.0</p>
      <h1 className="mt-2 text-4xl font-semibold tracking-tight">icec-web</h1>
      <p className="mt-3 text-slate-600 dark:text-slate-400">
        Browser-based, API-first replacement for the ICAO Carbon Emissions Calculator (ICEC) v6.0
        for UN agencies and other organisations that need to calculate, track, and report
        air-travel CO₂ emissions under the new 4-cabin methodology.
      </p>

      <div className="mt-8 flex gap-3">
        <Button asChild>
          <Link href="/dashboard">Open dashboard</Link>
        </Button>
        <Button variant="outline" asChild>
          <Link href="/docs/methodology">Read methodology</Link>
        </Button>
      </div>

      <div className="mt-12 grid gap-4 sm:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>4-cabin methodology</CardTitle>
            <CardDescription>Y / W / C / F seat-area weighted allocation</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-slate-600 dark:text-slate-400">
            Implements the ICEC v6 4-cabin allocation alongside the legacy 2-cabin baseline so you
            can run both and bridge historical inventories.
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>ERP-friendly</CardTitle>
            <CardDescription>JSON / CSV / XLSX in, JSON-LD out</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-slate-600 dark:text-slate-400">
            Auto-maps every IATA cabin letter (J, D, I, R, P, A, …) to the four ICEC classes with
            per-agency overrides — never silently defaults to economy.
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
