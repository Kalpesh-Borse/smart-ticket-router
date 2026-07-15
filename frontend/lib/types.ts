// The shape of a routing result returned by the backend API.
export interface RouteResult {
  category: string;
  priority: string; // "High" | "Medium" | "Low"
  assigned_team: string;
  reasoning: string;
  elapsed_ms: number;
}

// A sample ticket (GET /samples).
export interface Sample {
  id: string;
  text: string;
}

// One row of a benchmark run.
export interface BenchmarkRow extends RouteResult {
  id: string;
  text: string;
}

// The full benchmark result (POST /benchmark).
export interface BenchmarkResult {
  rows: BenchmarkRow[];
  count: number;
  ai_total_ms: number;
  manual_total_ms: number;
  speedup: number | null;
}
