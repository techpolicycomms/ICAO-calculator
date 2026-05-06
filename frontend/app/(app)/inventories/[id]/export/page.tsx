"use client";

import { useParams } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { API_BASE_URL } from "@/lib/api";

export default function ExportPage() {
  const params = useParams<{ id: string }>();
  const url = (fmt: string) => `${API_BASE_URL}/v1/inventories/${params.id}/export?format=${fmt}`;
  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Export inventory</h1>
      <p className="mt-2 text-sm text-slate-500">
        XLSX mirrors the ICEC v6 tabs for drop-in Greening-the-Blue reporting.
      </p>
      <div className="mt-6 grid gap-4 sm:grid-cols-3">
        {[
          { fmt: "xlsx", label: "Excel (.xlsx)", note: "Mirrors ICEC tabs" },
          { fmt: "pdf", label: "PDF report", note: "Branded summary" },
          { fmt: "jsonld", label: "JSON-LD", note: "Machine-readable" },
        ].map((f) => (
          <Card key={f.fmt}>
            <CardHeader>
              <CardTitle>{f.label}</CardTitle>
              <CardDescription>{f.note}</CardDescription>
            </CardHeader>
            <CardContent>
              <Button asChild>
                <a href={url(f.fmt)}>Download</a>
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
