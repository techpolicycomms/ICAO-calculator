"use client";

import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";

type DiffRow = {
  row_number: number;
  raw: string;
  mapped: "Y" | "W" | "C" | "F" | null;
  source: "default" | "override" | "unresolved";
  note: string | null;
};

type Preview = {
  total_rows: number;
  sample_rows: Array<Record<string, string>>;
  mapping_diff: DiffRow[];
  unresolved_count: number;
  detected_delimiter: string;
  detected_encoding: string;
};

export default function UploadPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onPreview() {
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const p = await apiFetch<Preview>(`/v1/inventories/${params.id}/upload`, {
        method: "POST", formData: fd,
      });
      setPreview(p);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  async function onCommit() {
    if (!file) return;
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      await apiFetch(`/v1/inventories/${params.id}/compute`, { method: "POST", formData: fd });
      router.push(`/inventories/${params.id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Compute failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Upload travel data</h1>
      <p className="mt-2 text-sm text-slate-500">
        Drop a CSV/XLSX with columns: <code>origin, destination, cabin_class, passengers</code>.
        We'll preview the cabin-letter mapping diff before commit.
      </p>

      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Step 1 · Choose file</CardTitle>
          <CardDescription>Auto-detects delimiter and encoding</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-3">
          <input type="file" accept=".csv,.xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          <Button onClick={onPreview} disabled={!file || busy}>{busy ? "Working…" : "Preview"}</Button>
        </CardContent>
      </Card>

      {error && <p className="mt-4 text-rose-600">{error}</p>}

      {preview && (
        <>
          <Card className="mt-6">
            <CardHeader>
              <CardTitle>Step 2 · Mapping diff</CardTitle>
              <CardDescription>
                {preview.total_rows} rows · delimiter <code>{preview.detected_delimiter}</code> ·
                encoding <code>{preview.detected_encoding}</code> ·
                {preview.unresolved_count > 0 ? (
                  <Badge variant="warning"> {preview.unresolved_count} unresolved</Badge>
                ) : (
                  <Badge variant="success"> all resolved</Badge>
                )}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <table className="w-full text-sm">
                <thead className="text-left text-slate-500">
                  <tr>
                    <th>Row</th><th>Raw letter</th><th>→</th><th>Mapped class</th><th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {preview.mapping_diff.slice(0, 200).map((d) => (
                    <tr key={d.row_number} className="border-t border-slate-200 dark:border-slate-800">
                      <td className="py-1">{d.row_number}</td>
                      <td>{d.raw}</td>
                      <td className="text-slate-400">→</td>
                      <td>
                        {d.mapped ?? <Badge variant="warning">unresolved</Badge>}
                      </td>
                      <td>
                        <Badge variant={d.source === "override" ? "default" : "outline"}>{d.source}</Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>

          <div className="mt-6 flex justify-end gap-2">
            <Button variant="outline" onClick={() => setPreview(null)}>Back</Button>
            <Button onClick={onCommit} disabled={preview.unresolved_count > 0 || busy}>
              {busy ? "Computing…" : "Commit & compute"}
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
