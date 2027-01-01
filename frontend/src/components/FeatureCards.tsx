const steps = [
  ["Transcript", "Captions are fetched with their timestamps."],
  ["Passages", "Text is split into pieces of about 900 characters."],
  ["Embeddings", "BGE-small turns each passage into a vector."],
  ["Top 5", "The passages closest in meaning to your question are picked."],
  ["Cited answer", "The answer is written from those passages, with timestamps."],
];

export default function FeatureCards() {
  return (
    <section className="max-w-6xl mx-auto px-6 pt-10 pb-24">
      <h2 className="text-3xl font-bold text-center">How Ask works</h2>
      <p className="mt-2 text-center text-zinc-400">
        Retrieval-augmented generation (RAG): search the video first, then answer.
      </p>

      <ol className="mt-8 grid gap-4 md:grid-cols-5">
        {steps.map(([title, text], i) => (
          <li key={title} className="step rounded-2xl p-5 text-slate-950" style={{ animationDelay: `${i * 0.6}s` }}>
            <span className="text-3xl font-black">{i + 1}</span>
            <h3 className="mt-2 font-bold">{title}</h3>
            <p className="mt-2 text-sm leading-6">{text}</p>
          </li>
        ))}
      </ol>

      <div className="glass glow mt-8 rounded-3xl p-8">
        <h3 className="text-2xl md:text-3xl font-bold text-center">
          Searching by meaning beats searching by keywords
        </h3>
        <p className="mt-2 text-center text-zinc-400">
          Questions where a relevant passage appeared in the top 3 results
        </p>
        {[
          ["LearnTube (meaning)", 54, "#ffd60a"],
          ["Keyword search (BM25)", 47, "#ff4d9d"],
        ].map(([label, score, color]) => (
          <div key={label} className="mt-6">
            <div className="flex justify-between gap-3 font-semibold">
              <span>{label}</span>
              <span>{score} of 56</span>
            </div>
            <div className="mt-2 h-4 rounded-full bg-zinc-950">
              <div
                className="h-4 rounded-full"
                style={{ width: `${(Number(score) / 56) * 100}%`, background: String(color) }}
              />
            </div>
          </div>
        ))}
        <p className="mt-6 text-center text-sm text-zinc-500">Measured on 7 videos.</p>
      </div>
    </section>
  );
}
