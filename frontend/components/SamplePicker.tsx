"use client";

import { useEffect, useState } from "react";
import { getSamples } from "@/lib/api";
import { Sample } from "@/lib/types";

type Status = "loading" | "ready" | "error";

/** A dropdown that loads a sample ticket's text into the form. Always visible. */
export default function SamplePicker({ onPick }: { onPick: (text: string) => void }) {
  const [samples, setSamples] = useState<Sample[]>([]);
  const [status, setStatus] = useState<Status>("loading");

  useEffect(() => {
    getSamples()
      .then((s) => {
        setSamples(s);
        setStatus("ready");
      })
      .catch((err) => {
        console.error("Could not load sample tickets:", err);
        setStatus("error");
      });
  }, []);

  const placeholder =
    status === "loading"
      ? "Loading examples…"
      : status === "error"
        ? "Examples unavailable — is the API running on :8000?"
        : "Choose a sample ticket…";

  return (
    <select
      disabled={status !== "ready"}
      defaultValue=""
      onChange={(e) => {
        const s = samples.find((x) => x.id === e.target.value);
        if (s) onPick(s.text);
        e.target.value = "";
      }}
      className="w-full rounded-lg border border-slate-300 bg-transparent px-3 py-2 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-60 dark:border-slate-700 sm:w-80"
    >
      <option value="" disabled>
        {placeholder}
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
