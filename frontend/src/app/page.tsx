"use client";

import { useState } from "react";

import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import SearchSection from "@/components/SearchSection";
import FeatureCards from "@/components/FeatureCards";
import Results from "@/components/Results";

export default function Home() {

  const [youtubeUrl, setYoutubeUrl] = useState("");

  const [response, setResponse] = useState<any>(null);

  const [loading, setLoading] = useState(false);
  const [question, setQuestion] = useState("");
  const [askLoading, setAskLoading] = useState(false);
  const [answer, setAnswer] = useState<any>(null);

  async function generateNotes() {

    try {

      setLoading(true);

      const res = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/generate-notes`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            youtube_url: youtubeUrl,
          }),
        }
      );

      const text = await res.text();

      if (!res.ok) {
        throw new Error(
          `Backend Error ${res.status}: ${text}`
        );
      }

      setResponse(
        JSON.parse(text)
      );

    } catch (err) {

      alert(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );

    } finally {

      setLoading(false);

    }

  }

  async function askAboutVideo() {
    if (!youtubeUrl.trim() || !question.trim()) return;

    try {
      setAskLoading(true);
      setAnswer(null);
      const res = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/ask`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            youtube_url: youtubeUrl,
            question,
          }),
        }
      );

      const text = await res.text();
      if (!res.ok) {
        throw new Error(`Backend Error ${res.status}: ${text}`);
      }
      setAnswer(JSON.parse(text));
    } catch (err) {
      alert(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setAskLoading(false);
    }
  }

  return (

    <main className="min-h-screen">

      <Navbar />

      <Hero />

      <SearchSection
        youtubeUrl={youtubeUrl}
        setYoutubeUrl={setYoutubeUrl}
        generateNotes={generateNotes}
        loading={loading}
      />

      <section className="max-w-5xl mx-auto px-6 pb-12">
        <div className="rounded-3xl border border-zinc-800 bg-zinc-900/40 p-8">
          <h2 className="text-2xl font-bold mb-2">Ask about this video</h2>
          <p className="text-zinc-400 mb-5">
            Answers use retrieved transcript passages and include timestamps.
          </p>
          <form
            className="flex flex-col sm:flex-row gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              void askAboutVideo();
            }}
          >
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="What does the speaker say about…?"
              aria-label="Question about the video"
              className="flex-1 rounded-xl border border-zinc-700 bg-zinc-950 px-4 py-3 text-white"
            />
            <button
              type="submit"
              disabled={askLoading || !youtubeUrl.trim() || !question.trim()}
              className="rounded-xl bg-white px-6 py-3 font-semibold text-black disabled:opacity-50"
            >
              {askLoading ? "Searching transcript…" : "Ask"}
            </button>
          </form>

          {answer && (
            <div className="mt-7 space-y-5">
              <div>
                <h3 className="font-semibold mb-2">Answer</h3>
                <p className="whitespace-pre-wrap leading-7 text-zinc-300">
                  {answer.answer}
                </p>
              </div>
                {answer.sources?.length > 0 && !/couldn.t find/i.test(answer.answer) && (
                <div>
                  <h3 className="font-semibold mb-2">Retrieved passages</h3>
                  <ul className="space-y-3">
                    {answer.sources.map((source: any, index: number) => {
                      const totalSeconds = Math.floor((source.start_ms || 0) / 1000);
                      const timestamp = `${Math.floor(totalSeconds / 60)}:${String(totalSeconds % 60).padStart(2, "0")}`;
                      const sourceUrl = `${youtubeUrl}${youtubeUrl.includes("?") ? "&" : "?"}t=${totalSeconds}s`;
                      return (
                        <li key={`${source.start_ms}-${index}`} className="rounded-xl bg-zinc-950/70 p-4 text-zinc-300">
                          <a className="text-blue-300 hover:underline" href={sourceUrl} target="_blank" rel="noreferrer">
                            {timestamp} ↗
                          </a>
                          <p className="mt-2">{source.text}</p>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </section>

      {!response && (

        <FeatureCards />

      )}

      <Results
        response={response}
      />

    </main>

  );

}
