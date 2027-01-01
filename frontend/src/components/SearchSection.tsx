import type { ReactNode } from "react";

interface SearchSectionProps {
  youtubeUrl: string;
  setYoutubeUrl: (value: string) => void;
  generateNotes: () => void;
  loading: boolean;
  tab: "notes" | "ask";
  setTab: (tab: "notes" | "ask") => void;
  children: ReactNode;
}

export default function SearchSection({
  youtubeUrl, setYoutubeUrl, generateNotes, loading, tab, setTab, children,
}: SearchSectionProps) {
  return (
    <div className="w-full max-w-4xl mx-auto px-6 pb-10">
      <div className="rise glass glow rounded-3xl p-6 md:p-8">
        <input
          type="text"
          value={youtubeUrl}
          onChange={(e) => setYoutubeUrl(e.target.value)}
          placeholder="Paste a YouTube link"
          aria-label="YouTube link"
          className="w-full rounded-2xl bg-zinc-950 border border-zinc-700 px-5 py-4 text-lg text-white placeholder:text-zinc-500 focus:border-cyan-300"
        />

        <div className="my-5 flex gap-2 rounded-2xl bg-zinc-950 p-1">
          {(["notes", "ask"] as const).map((name) => (
            <button
              key={name}
              type="button"
              aria-pressed={tab === name}
              onClick={() => setTab(name)}
              className={`flex-1 rounded-xl py-2 font-semibold ${tab === name ? "bg-pink-500 text-white" : "text-zinc-400 hover:text-white"}`}
            >
              {name === "notes" ? "Notes" : "Ask"}
            </button>
          ))}
        </div>

        {tab === "notes" ? (
          <>
            <button
              type="button"
              onClick={generateNotes}
              disabled={loading || !youtubeUrl.trim()}
              className="pop w-full rounded-2xl bg-cyan-300 py-4 text-lg font-semibold text-slate-950 hover:bg-cyan-200 disabled:opacity-50"
            >
              {loading ? "Writing your notes…" : "Generate notes"}
            </button>
            {loading && (
              <p role="status" className="mt-3 text-center text-sm text-zinc-400">
                This can take a few minutes. Keep this page open.
              </p>
            )}
          </>
        ) : (
          children
        )}
      </div>
    </div>
  );
}
