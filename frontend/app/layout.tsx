import type { Metadata } from "next";
import "./globals.css";
import Nav from "@/components/Nav";
import ThemeToggle from "@/components/ThemeToggle";

export const metadata: Metadata = {
  title: "Smart Ticket Router",
  description:
    "Route Memsy support tickets — category, priority, team, and reasoning — in seconds.",
};

// Runs before paint so the correct theme is applied with no flash of the wrong colors.
const noFlashTheme = `(function(){try{var t=localStorage.getItem('theme');var d=t?t==='dark':window.matchMedia('(prefers-color-scheme: dark)').matches;if(d)document.documentElement.classList.add('dark');}catch(e){}})();`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: noFlashTheme }} />
      </head>
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased dark:bg-slate-950 dark:text-slate-100">
        <header className="sticky top-0 z-10 border-b border-slate-200 bg-slate-50/80 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
          <div className="mx-auto flex max-w-4xl items-center justify-between gap-3 px-4 py-3">
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-lg text-white">
                🎫
              </div>
              <div className="leading-tight">
                <p className="text-sm font-semibold">Smart Ticket Router</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">Memsy support triage</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Nav />
              <ThemeToggle />
            </div>
          </div>
        </header>
        <main className="mx-auto max-w-4xl px-4 py-8">{children}</main>
        <footer className="mx-auto max-w-4xl px-4 py-8 text-center text-xs text-slate-400">
          AI-assisted triage · results are auditable via the reasoning field
        </footer>
      </body>
    </html>
  );
}
