"use client";

import { useRef, useState } from "react";
import { routeTicket } from "@/lib/api";
import { RouteResult } from "@/lib/types";
import ResultCard from "./ResultCard";
import SamplePicker from "./SamplePicker";

export default function TicketRouter() {
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<RouteResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  function showToast(msg: string) {
    setToast(msg);
    setTimeout(() => setToast(null), 2500);
  }

  function clearFile() {
    setFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  async function onSubmit() {
    if (!text.trim() && !file) {
      setError("Please enter a ticket or attach a document first.");
      return;
    }
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const r = await routeTicket(text, file);
      setResult(r);
      showToast(`✓ Routed in ${r.elapsed_ms} ms`);
    } catch {
      setError("Couldn't reach the router API. Is the backend running on port 8000?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition dark:border-slate-800 dark:bg-slate-900">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <span className="text-sm font-medium text-slate-500 dark:text-slate-400">Support ticket</span>
          <SamplePicker onPick={(t) => setText(t)} />
        </div>

        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={6}
          placeholder="e.g. Ingestion is returning 502s and our production app is down"
          className="w-full resize-y rounded-lg border border-slate-300 bg-transparent p-3 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700"
        />

        {/* Document upload */}
        <div className="mt-3">
          {file ? (
            <div className="flex items-center justify-between rounded-lg bg-slate-100 px-3 py-2 text-sm dark:bg-slate-800">
              <span className="truncate">📎 {file.name}</span>
              <button
                onClick={clearFile}
                className="ml-3 text-xs text-slate-500 hover:text-red-500"
              >
                Remove
              </button>
            </div>
          ) : (
            <label className="inline-flex cursor-pointer items-center gap-2 text-sm text-slate-500 hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-400">
              📎 Attach a document (optional)
              <input
                ref={fileInputRef}
                type="file"
                accept=".txt,.log,.md,.csv,.pdf"
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                className="hidden"
              />
            </label>
          )}
        </div>

        <div className="mt-3 flex items-center justify-between">
          <span className="text-xs text-slate-400">{text.length} characters</span>
          <button
            onClick={onSubmit}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-500 active:scale-[0.98] disabled:opacity-60"
          >
            {loading && (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
            )}
            {loading ? "Routing…" : "Route ticket"}
          </button>
        </div>
      </div>

      {error && (
        <div className="animate-fade-in rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-300">
          {error}
        </div>
      )}

      {result && <ResultCard result={result} />}

      {/* success toast */}
      {toast && (
        <div className="animate-fade-in-up fixed bottom-6 right-6 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white shadow-lg">
          {toast}
        </div>
      )}
    </div>
  );
}
