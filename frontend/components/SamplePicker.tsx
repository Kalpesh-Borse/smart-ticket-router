"use client";

import { useEffect, useState } from "react";
import { getSamples } from "@/lib/api";
import { Sample } from "@/lib/types";

/** A dropdown that loads a sample ticket's text into the form. */
export default function SamplePicker({ onPick }: { onPick: (text: string) => void }) {
  const [samples, setSamples] = useState<Sample[]>([]);

  useEffect(() => {
    getSamples()
      .then(setSamples)
      .catch(() => setSamples([]));
  }, []);

  if (samples.length === 0) return null;

  return (
    <select
      defaultValue=""
      onChange={(e) => {
        const s = samples.find((x) => x.id === e.target.value);
        if (s) onPick(s.text);
        e.target.value = "";
      }}
      className="rounded-lg border border-slate-300 bg-transparent px-3 py-1.5 text-sm outline-none transition focus:border-indigo-500 dark:border-slate-700"
    >
      <option value="" disabled>
        Try an example…
      </option>
      {samples.map((s) => (
        <option key={s.id} value={s.id}>
          {s.id}: {s.text.slice(0, 45)}
          {s.text.length > 45 ? "…" : ""}
        </option>
      ))}
    </select>
  );
}
