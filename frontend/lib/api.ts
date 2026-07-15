import { BenchmarkResult, RouteResult, Sample } from "./types";

// Base URL of the Python backend. Configurable via .env.local (NEXT_PUBLIC_API_URL).
const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/**
 * Send one ticket (and an optional document) to the backend and get its routing
 * decision. Uses multipart so text and a file can be sent together.
 */
export async function routeTicket(text: string, file?: File | null): Promise<RouteResult> {
  const form = new FormData();
  form.append("text", text);
  if (file) form.append("file", file);

  const res = await fetch(`${API_URL}/route/upload`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`API returned ${res.status}`);
  return res.json();
}

/** Fetch the sample tickets for the "try an example" picker. */
export async function getSamples(): Promise<Sample[]> {
  const res = await fetch(`${API_URL}/samples`);
  if (!res.ok) throw new Error(`API returned ${res.status}`);
  return res.json();
}

/** Route all sample tickets and get the manual-vs-AI comparison. */
export async function runBenchmark(manualSeconds: number): Promise<BenchmarkResult> {
  const res = await fetch(
    `${API_URL}/benchmark?manual_seconds_per_ticket=${manualSeconds}`,
    { method: "POST" },
  );
  if (!res.ok) throw new Error(`API returned ${res.status}`);
  return res.json();
}
