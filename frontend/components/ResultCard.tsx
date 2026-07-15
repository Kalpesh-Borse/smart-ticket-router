"use client";

import { useState } from "react";
import { RouteResult } from "@/lib/types";

const PRIORITY_STYLES: Record<string, string> = {
  High: "bg-red-100 text-red-700 dark:bg-red-950/50 dark:text-red-300",
  Medium: "bg-amber-100 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300",
  Low: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300",
};

export default function ResultCard({ result }: { result: RouteResult }) {
  const isInsufficient = result.category === "Insufficient / Irrelevant";
  const isReview = result.category === "Other / Needs Review";

  const json = JSON.stringify(
    {
      category: result.category,
      priority: result.priority,
      assigned_team: result.assigned_team,
      reasoning: result.reasoning,
    },
    null,
    2,
  );

  // Not a usable ticket -> a clear "please clarify" panel, not a routed card.
  if (isInsufficient) {
    return (
      <div className="animate-fade-in-up space-y-3">
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-900/50 dark:bg-amber-950/40 dark:text-amber-200">
          <p className="font-medium">⚠️ We couldn&apos;t identify a clear issue</p>
          <p className="mt-1">{result.reasoning}</p>
        </div>
        <JsonBlock json={json} />
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      {isReview && (
        <p className="rounded-lg bg-slate-100 px-3 py-2 text-xs text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          A genuine Memsy issue that doesn&apos;t fit a standard category — routed to a human to review.
        </p>
      )}

      <div className="flex items-start justify-between gap-3">
        <h3 className="text-lg font-semibold">{result.category}</h3>
        <span
          className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-semibold ${
            PRIORITY_STYLES[result.priority] ?? "bg-slate-100 text-slate-600"
          }`}
        >
          {result.priority}
        </span>
      </div>

      <dl className="grid grid-cols-1 gap-2 text-sm sm:grid-cols-3">
        <Field label="Priority" value={result.priority} />
        <Field label="Assigned team" value={result.assigned_team} />
        <Field label="Routed in" value={`${result.elapsed_ms} ms`} />
      </dl>

      <div>
        <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Reasoning</p>
        <p className="mt-1 text-sm">{result.reasoning}</p>
      </div>

      <JsonBlock json={json} />
    </div>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-slate-50 px-3 py-2 transition hover:bg-slate-100 dark:bg-slate-800/60 dark:hover:bg-slate-800">
      <dt className="text-xs text-slate-400">{label}</dt>
      <dd className="mt-0.5 font-medium">{value}</dd>
    </div>
  );
}

function JsonBlock({ json }: { json: string }) {
  const [show, setShow] = useState(false);
  const [copied, setCopied] = useState(false);

  async function copy() {
    try {
      await navigator.clipboard.writeText(json);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard may be unavailable; ignore
    }
  }

  return (
    <div>
      <div className="flex items-center gap-3">
        <button
          onClick={() => setShow((v) => !v)}
          className="text-xs font-medium text-indigo-600 hover:underline dark:text-indigo-400"
        >
          {show ? "Hide" : "Show"} raw JSON
        </button>
        {show && (
          <button
            onClick={copy}
            className="text-xs font-medium text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
          >
            {copied ? "✓ Copied" : "Copy"}
          </button>
        )}
      </div>
      {show && (
        <pre className="animate-fade-in mt-2 overflow-x-auto rounded-lg bg-slate-900 p-3 text-xs text-slate-100 dark:bg-black/40">
          {json}
        </pre>
      )}
    </div>
  );
}
