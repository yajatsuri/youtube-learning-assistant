interface TimelineProps {
  videoId: string;
  sources: { start_ms: number | null; text: string }[];
  answer: string;
}

const clock = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

export default function Timeline({ videoId, sources, answer }: TimelineProps) {
  const times = sources
    .filter((s) => s.start_ms !== null)
    .map((s) => Math.floor((s.start_ms as number) / 1000))
    .sort((a, b) => a - b);

  if (times.length === 0 || /couldn.t find/i.test(answer)) return null;

  // The video length is unknown, so the line ends at the last retrieved passage.
  const end = Math.max(times[times.length - 1], 1);
  const link = (t: number) => `https://youtu.be/${videoId}?t=${t}`;
  // Timestamps written in [brackets] in the answer. If there are none, highlight all.
  const cited: string[] = (answer.match(/\[[^\]]*\]/g) ?? []).join(" ").match(/\d+:\d{2}/g) ?? [];
  const isCited = (t: number) => cited.length === 0 || cited.includes(clock(t));

  return (
    <div className="mt-5">
      <p className="text-sm text-zinc-400">
        Retrieved passages up to {clock(end)}. Bright ones are cited in the answer.
      </p>
      <div className="relative mx-2 my-4 h-1 rounded-full bg-zinc-800">
        {times.map((t, i) => (
          <a
            key={i}
            href={link(t)}
            target="_blank"
            rel="noreferrer"
            aria-label={`Open video at ${clock(t)}`}
            title={clock(t)}
            style={{ left: `${(t / end) * 100}%` }}
            className={`absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full hover:scale-125 ${isCited(t) ? "bg-cyan-300 shadow-[0_0_14px_#ffd60a]" : "bg-zinc-600"}`}
          />
        ))}
      </div>
      <div className="flex flex-wrap gap-2">
        {times.map((t, i) => (
          <a
            key={i}
            href={link(t)}
            target="_blank"
            rel="noreferrer"
            className={`rounded-lg border px-3 py-1 text-sm hover:border-cyan-300 ${isCited(t) ? "border-cyan-300 text-blue-300" : "border-zinc-800 text-zinc-500"}`}
          >
            {clock(t)}
          </a>
        ))}
      </div>
    </div>
  );
}
