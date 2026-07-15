import TicketRouter from "@/components/TicketRouter";

const HIGHLIGHTS = [
  { icon: "🎯", title: "Accurate routing", text: "Category, priority, and team from the ticket's real impact." },
  { icon: "🛡️", title: "Reliable JSON", text: "A strict schema guarantees a clean, machine-readable result." },
  { icon: "⚡", title: "Seconds, not minutes", text: "Routes in about a second, with an auditable reason." },
];

export default function Home() {
  return (
    <div className="space-y-8">
      {/* hero */}
      <section className="animate-fade-in-up text-center">
        <span className="inline-block rounded-full bg-indigo-100 px-3 py-1 text-xs font-medium text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
          Memsy · AI-assisted support triage
        </span>
        <h2 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
          Route any support ticket in seconds
        </h2>
        <p className="mx-auto mt-3 max-w-xl text-sm text-slate-500 dark:text-slate-400">
          Paste a ticket or attach a document. The router returns its category, priority,
          owning team, and a one-line reason — as structured JSON you can trust.
        </p>
      </section>

      {/* highlights */}
      <section className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {HIGHLIGHTS.map((h) => (
          <div
            key={h.title}
            className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="text-xl">{h.icon}</div>
            <p className="mt-2 text-sm font-semibold">{h.title}</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{h.text}</p>
          </div>
        ))}
      </section>

      {/* the tool */}
      <section>
        <TicketRouter />
      </section>
    </div>
  );
}
