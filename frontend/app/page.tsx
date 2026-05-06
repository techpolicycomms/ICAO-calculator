async function fetchBackendHealth(): Promise<{
  status: "ok" | "down";
  detail: string;
}> {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
  try {
    const res = await fetch(`${base}/health`, { cache: "no-store" });
    if (!res.ok) {
      return { status: "down", detail: `HTTP ${res.status}` };
    }
    const body = (await res.json()) as { status: string; version: string };
    return { status: "ok", detail: `v${body.version}` };
  } catch (err) {
    return {
      status: "down",
      detail: err instanceof Error ? err.message : "unreachable",
    };
  }
}

export default async function HomePage() {
  const backend = await fetchBackendHealth();
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <header className="mb-10">
        <p className="text-xs uppercase tracking-widest text-slate-500">
          Phase 0 · Bootstrap
        </p>
        <h1 className="mt-2 text-4xl font-semibold tracking-tight">
          icec-web
        </h1>
        <p className="mt-3 text-slate-600 dark:text-slate-400">
          Open-source, browser-based, API-first replacement for the ICAO
          Carbon Emissions Calculator (ICEC) v6.0.
        </p>
      </header>

      <section className="rounded-lg border border-slate-200 p-6 dark:border-slate-800">
        <h2 className="text-lg font-medium">Service status</h2>
        <dl className="mt-4 grid grid-cols-[8rem_1fr] gap-y-2 text-sm">
          <dt className="text-slate-500">Frontend</dt>
          <dd>
            <span className="inline-block rounded-full bg-emerald-500/15 px-2 py-0.5 text-emerald-700 dark:text-emerald-300">
              up
            </span>
          </dd>
          <dt className="text-slate-500">Backend</dt>
          <dd>
            {backend.status === "ok" ? (
              <span className="inline-block rounded-full bg-emerald-500/15 px-2 py-0.5 text-emerald-700 dark:text-emerald-300">
                up · {backend.detail}
              </span>
            ) : (
              <span className="inline-block rounded-full bg-rose-500/15 px-2 py-0.5 text-rose-700 dark:text-rose-300">
                down · {backend.detail}
              </span>
            )}
          </dd>
        </dl>
      </section>

      <section className="mt-8 rounded-lg border border-amber-300/60 bg-amber-50 p-4 text-sm text-amber-900 dark:border-amber-500/30 dark:bg-amber-950/40 dark:text-amber-200">
        <strong className="font-semibold">Disclaimer.</strong> Unofficial
        implementation of the ICAO ICEC v6 methodology. For official UN
        reporting, consult the ICAO carbon emissions calculator at icao.int.
      </section>

      <footer className="mt-12 text-xs text-slate-500">
        AGPL-3.0-or-later · See <code>README.md</code> for the build phases.
      </footer>
    </main>
  );
}
