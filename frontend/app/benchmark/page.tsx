import Benchmark from "@/components/Benchmark";

export default function BenchmarkPage() {
  return (
    <div className="space-y-6">
      <section className="animate-fade-in-up">
        <h2 className="text-2xl font-bold tracking-tight">Manual vs AI routing</h2>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Route all sample tickets and compare how long a human would take against how
          long the router takes. This is the before/after evidence.
        </p>
      </section>
      <Benchmark />
    </div>
  );
}
