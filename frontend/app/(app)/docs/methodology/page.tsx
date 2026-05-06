import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function MethodologyDocs() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-8 space-y-6">
      <h1 className="text-3xl font-semibold tracking-tight">ICEC v6 methodology</h1>
      <p className="text-sm text-slate-500">
        Mirrors the ICAO ICEC v6 user guide. This is an unofficial summary; for the
        canonical reference see the ICAO publication.
      </p>

      <Card>
        <CardHeader><CardTitle>Per-route calculation</CardTitle></CardHeader>
        <CardContent className="text-sm space-y-2">
          <ol className="list-decimal pl-5 space-y-1">
            <li>Resolve airport pair to great-circle distance + ICAO route correction.</li>
            <li>Look up scheduled aircraft on the route (direct + one-stop fallback).</li>
            <li>Per aircraft, apply fuel-burn quadratic in distance (a + b·d + c·d²).</li>
            <li>Allocate fuel to cabin via 4-cabin seat-area weighting (Y=1.0, W=1.5, C=4.0, F=5.0).</li>
            <li>Per-pax fuel × 3.16 kg CO₂ per kg jet fuel = per-pax CO₂.</li>
            <li>Weighted average across aircraft, weighted by frequency.</li>
            <li>Scenario range = min/max across aircraft (NOT a statistical CI).</li>
          </ol>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Cabin-letter mapping</CardTitle>
          <CardDescription>From full IATA letters (J, D, I, R, P, A, …) to Y / W / C / F</CardDescription>
        </CardHeader>
        <CardContent className="text-sm space-y-2">
          <p>The default mapping covers common GDS conventions; agencies can override per letter.</p>
          <ul className="list-disc pl-5 space-y-1">
            <li><strong>Y</strong> economy: Y, B, M, H, K, L, Q, T, V, X, N, S, G, U, O</li>
            <li><strong>W</strong> premium economy: W, E, P (P often varies; configurable)</li>
            <li><strong>C</strong> business: C, J, D, I, Z, R</li>
            <li><strong>F</strong> first: F, A</li>
          </ul>
          <p>Letters not in the active mapping never silently default to economy — they are held as <em>unresolved</em> for explicit review.</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Charter / fuel-based flows</CardTitle></CardHeader>
        <CardContent className="text-sm space-y-2">
          <p><strong>By aircraft</strong> — whole-flight CO₂ for a specific aircraft + route.</p>
          <p><strong>By passenger</strong> — per-passenger CO₂ with a custom load factor (default 70 %).</p>
          <p><strong>By fuel</strong> — last-resort mode for agencies with fuel-uplift data (e.g., WFP). Inputs in kg / L / gal; supports Jet A-1, Jet A, JP-8, and SAF blends.</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Error catalogue (mirrors Excel tool, pp. 11–12)</CardTitle></CardHeader>
        <CardContent className="text-sm">
          <table className="w-full text-xs">
            <thead className="text-left text-slate-500"><tr><th>Code</th><th>Message</th></tr></thead>
            <tbody>
              <tr><td className="py-1 font-mono">unknown_airport</td><td>Airport code not recognised.</td></tr>
              <tr><td className="font-mono">rail_not_supported</td><td>Rail station codes are not supported. ICEC calculates aviation emissions only.</td></tr>
              <tr><td className="font-mono">no_schedule</td><td>Unable to find direct flight or one-stop connection.</td></tr>
              <tr><td className="font-mono">cabin_unavailable</td><td>Cabin not configured on aircraft (falls back to economy with warning).</td></tr>
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
