interface NavbarProps {
  onNewVideo: () => void;
  showNew: boolean;
  disabled: boolean;
}

export default function Navbar({ onNewVideo, showNew, disabled }: NavbarProps) {
  return (
    <nav className="glass fixed top-4 left-1/2 -translate-x-1/2 z-50 w-[94%] max-w-6xl rounded-2xl px-5 py-3 flex items-center justify-between gap-3">
      <div className="text-xl font-bold tracking-tight">LearnTube</div>
      <div className="flex items-center gap-3">
        {showNew && (
          <button
            type="button"
            onClick={onNewVideo}
            disabled={disabled}
            className="rounded-xl bg-cyan-300 px-4 py-2 font-semibold text-slate-950 hover:bg-cyan-200 disabled:opacity-50"
          >
            + New video
          </button>
        )}
        <a
          href="https://github.com/yajatsuri/youtube-learning-assistant"
          target="_blank"
          rel="noopener noreferrer"
          className="rounded-xl border border-zinc-700 px-4 py-2 font-semibold hover:border-cyan-300"
        >
          GitHub
        </a>
      </div>
    </nav>
  );
}
