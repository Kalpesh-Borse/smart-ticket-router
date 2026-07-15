"use client";

import { useState } from "react";
import { runBenchmark } from "@/lib/api";
import { BenchmarkResult } from "@/lib/types";

const PRIORITY_STYLES: Record<string, string> = {
  High: "bg-red-100 text-red-700 dark:bg-red-950/50 dark:text-red-300",
  Medium: "bg-amber-100 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300",
  Low: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300",
};

export default function Benchmark() {
  const [manualSeconds, setManualSeconds] = useState(45);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<BenchmarkResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setError(null);
    setData(null);
    setLoading(true);
    try {
      setData(await runBenchmark(manualSeconds));
    } catch {
      setError("Couldn't reach the router API. Is the backend running on port 8000?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <label className="text-sm">
          <span className="mb-1 block text-slate-500 dark:text-slate-400">
            Manual routing time per ticket (seconds)
          </span>
          <input
            type="number"
            min={5}
            max={600}
            value={manualSeconds}
            onChange={(e) => setManualSeconds(Number(e.target.value) || 45)}
            className="w-32 rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm outline-none focus:border-indigo-500 dark:border-slate-700"
          />
        </label>
        <button
          onClick={run}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-500 active:scale-[0.98] disabled:opacity-60"
        >
          {loading && (
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
          )}
          {loading ? "Routing 20 tickets…" : "Run benchmark (20 tickets)"}
        </button>
        <span className="text-xs text-slate-400">Runs all sample tickets — uses ~20 API calls.</span>
      </div>

      {error && (
        <div className="animate-fade-in rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-300">
          {error}
        </div>
      )}

      {data && (
        <div className="animate-fade-in-up space-y-6">
          {/* metric cards */}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <Metric label="Manual (estimate)" value={`${(data.manual_total_ms / 60000).toFixed(1)} min`} tone="slate" />
            <Metric label="AI total" value={`${(data.ai_total_ms / 1000).toFixed(1)} s`} tone="indigo" />
            <Metric label="Speed-up" value={data.speedup ? `~${data.speedup}× faster` : "—"} tone="emerald" />
          </div>

          {/* visual comparison bars */}
          <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <Bar label="Manual" widthPct={100} caption={`${(data.manual_total_ms / 60000).toFixed(1)} min`} color="bg-slate-400" />
            <Bar
              label="AI"
              widthPct={Math.max(1, (data.ai_total_ms / data.manual_total_ms) * 100)}
              caption={`${(data.ai_total_ms / 1000).toFixed(1)} s`}
              color="bg-indigo-500"
            />
          </div>

          {/* per-ticket table */}
          <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-400 dark:border-slate-800">
                <tr>
                  <th className="px-4 py-3">#</th>
                  <th className="px-4 py-3">Ticket</th>
                  <th className="px-4 py-3">Category</th>
                  <th className="px-4 py-3">Priority</th>
                  <th className="px-4 py-3">Team</th>
                  <th className="px-4 py-3">ms</th>
                </tr>
              </thead>
              <tbody>
                {data.rows.map((row) => (
                  <tr key={row.id} className="border-b border-slate-100 last:border-0 dark:border-slate-800/60">
                    <td className="px-4 py-3 text-slate-400">{row.id}</td>
                    <td className="max-w-xs truncate px-4 py-3">{row.text}</td>
                    <td className="px-4 py-3">{row.category}</td>
                    <td className="px-4 py-3">
                      <span
                        className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                          PRIORITY_STYLES[row.priority] ?? "bg-slate-100 text-slate-600"
                        }`}
                      >
                        {row.priority}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{row.assigned_team}</td>
                    <td className="px-4 py-3 text-slate-400">{row.elapsed_ms}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

function Metric({ label, value, tone }: { label: string; value: string; tone: string }) {
  const tones: Record<string, string> = {
    slate: "text-slate-700 dark:text-slate-200",
    indigo: "text-indigo-600 dark:text-indigo-400",
    emerald: "text-emerald-600 dark:text-emerald-400",
  };
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <p className="text-xs text-slate-400">{label}</p>
      <p className={`mt-1 text-2xl font-bold ${tones[tone]}`}>{value}</p>
    </div>
  );
}

function Bar({ label, widthPct, caption, color }: { label: string; widthPct: number; caption: string; color: string }) {
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
        <span>{label}</span>
        <span>{caption}</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
        <div className={`h-full rounded-full ${color} transition-all duration-700`} style={{ width: `${widthPct}%` }} />
      </div>
    </div>
  );
}
