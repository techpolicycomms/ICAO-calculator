"use client";

import { useParams, useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { API_BASE_URL, apiFetch } from "@/lib/api";

type Cabin = "Y" | "W" | "C" | "F";

type DiffRow = {
  row_number: number;
  raw: string;
  mapped: Cabin | null;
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
  const [resolutions, setResolutions] = useState<Record<string, Cabin>>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const unresolvedLetters = useMemo(() => {
    if (!preview) return [];
    const letters = new Set<string>();
    preview.mapping_diff.forEach((d) => {
      if (d.mapped === null) letters.add(d.raw || "(empty)");
    });
    return Array.from(letters).sort();
  }, [preview]);

  const remainingUnresolved = useMemo(() => {
    if (!preview) return 0;
    return preview.mapping_diff.filter((d) => d.mapped === null && !resolutions[d.raw]).length;
  }, [preview, resolutions]);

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
        Drop a CSV/XLSX with columns: <code>origin, destination, cabin_class, passengers</code>{" "}
        (optional: <code>traveller_id, dept, cost_centre</code>). We&apos;ll preview the
        cabin-letter mapping diff before commit.
      </p>

      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Step 1 · Choose file</CardTitle>
          <CardDescription>
            Auto-detects delimiter and encoding ·{" "}
            <a className="underline" href={`${API_BASE_URL}/v1/templates/csv`}>download CSV template</a>
            {" · "}
            <a className="underline" href={`${API_BASE_URL}/v1/templates/xlsx`}>XLSX template</a>
          </CardDescription>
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
              {unresolvedLetters.length > 0 && (
                <div className="mb-4 rounded-md border border-amber-300/60 bg-amber-50 p-4 text-sm dark:border-amber-500/30 dark:bg-amber-950/30">
                  <p className="mb-2 font-medium">Resolve the following letters:</p>
                  <ul className="space-y-2">
                    {unresolvedLetters.map((letter) => (
                      <li key={letter} className="flex items-center gap-2">
                        <Badge variant="outline">{letter}</Badge>
                        <span className="text-slate-500">→</span>
                        {(["Y", "W", "C", "F"] as const).map((c) => (
                          <Button
                            key={c}
                            size="sm"
                            variant={resolutions[letter] === c ? "default" : "outline"}
                            onClick={() => setResolutions((r) => ({ ...r, [letter]: c }))}
                          >
                            {c}
                          </Button>
                        ))}
                      </li>
                    ))}
                  </ul>
                  <p className="mt-2 text-xs text-slate-500">
                    Tip: persist these as agency-wide overrides under Admin → Cabin mappings.
                  </p>
                </div>
              )}

              <table className="w-full text-sm">
                <thead className="text-left text-slate-500">
                  <tr>
                    <th>Row</th><th>Raw</th><th>→</th><th>Mapped</th><th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {preview.mapping_diff.slice(0, 200).map((d) => (
                    <tr key={d.row_number} className="border-t border-slate-200 dark:border-slate-800">
                      <td className="py-1">{d.row_number}</td>
                      <td>{d.raw || <span className="text-slate-400">(empty)</span>}</td>
                      <td className="text-slate-400">→</td>
                      <td>
                        {d.mapped ?? resolutions[d.raw] ?? <Badge variant="warning">unresolved</Badge>}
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
            <Button variant="outline" onClick={() => { setPreview(null); setResolutions({}); }}>Back</Button>
            <Button onClick={onCommit} disabled={remainingUnresolved > 0 || busy}>
              {busy ? "Computing…" : `Commit & compute${remainingUnresolved > 0 ? ` (${remainingUnresolved} pending)` : ""}`}
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
