"use client";

import { FormEvent, useState } from "react";

type Citation = {
  n: number;
  title: string;
  video_id: string;
  start_sec: number;
  timestamp: string;
  url: string;
};

type AskResult = {
  outcome: "answered" | "refused_weak" | "refused_llm";
  answer: string;
  citations: Citation[];
};

export default function Home() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<AskResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function ask(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(
          typeof body?.detail === "string" ? body.detail : "The request failed.",
        );
      }
      setResult(await response.json());
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "The request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto w-full max-w-3xl p-6 sm:p-8">
      <h1 className="text-3xl font-bold">6.006 Lecture Q&amp;A</h1>
      <p className="mt-2 text-zinc-400">
        Ask about MIT 6.006, lectures 1 to 10. Answers link to the moment in the
        video.
      </p>

      <form onSubmit={ask} className="mt-6 flex flex-col gap-3 sm:flex-row">
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="How does chaining handle collisions?"
          aria-label="Your question"
          minLength={3}
          maxLength={500}
          required
          className="flex-1 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-3"
        />
        <button
          disabled={loading}
          className="rounded-lg bg-blue-600 px-5 py-3 font-medium disabled:opacity-50"
        >
          {loading ? "Searching..." : "Ask"}
        </button>
      </form>

      {error && (
        <p role="alert" className="mt-6 text-red-400">
          {error}
        </p>
      )}

      {result && (
        <section className="mt-8" aria-live="polite">
          <p className="whitespace-pre-wrap leading-7">{result.answer}</p>
          {result.citations.length > 0 && (
            <ul className="mt-6 space-y-2">
              {result.citations.map((citation) => (
                <li key={citation.n}>
                  <a
                    href={citation.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-400 underline underline-offset-4"
                  >
                    [{citation.n}] {citation.title} at {citation.timestamp}
                  </a>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      <footer className="mt-12 text-sm text-zinc-500">
        Captions from MIT OpenCourseWare 6.006, Spring 2020, licensed CC BY-NC-SA
        4.0.
      </footer>
    </main>
  );
}
