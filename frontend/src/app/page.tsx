"use client";

import { useRef, useState } from "react";

import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import SearchSection from "@/components/SearchSection";
import FeatureCards from "@/components/FeatureCards";
import Results, { Notes, QA } from "@/components/Results";

// Everything on screen belongs to exactly one video.
type Session = {
  videoId: string;
  videoUrl: string;
  notes: Notes | null;
  qa: QA[];
};

// Lets two links to the same video count as the same video.
// The backend still does the real URL validation.
function videoKey(input: string): string {
  const raw = input.trim();
  try {
    const url = new URL(raw.includes("://") ? raw : `https://${raw}`);
    return url.searchParams.get("v") || url.pathname.split("/").filter(Boolean).pop() || raw;
  } catch {
    return raw;
  }
}

async function postJson(path: string, body: object) {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const text = await res.text();
  if (!res.ok) {
    let message = text;
    try {
      const data = JSON.parse(text);
      message = data.error || data.detail || text;
    } catch {}
    throw new Error(typeof message === "string" ? message : text);
  }
  return JSON.parse(text);
}

export default function Home() {

  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(false);
  const [question, setQuestion] = useState("");
  const [askLoading, setAskLoading] = useState(false);
  const activeVideo = useRef("");

  const busy = loading || askLoading;

  // Returns false if the request should not be sent.
  function canUseVideo(videoId: string) {
    if (busy && videoId !== activeVideo.current) {
      alert("Please wait for the current request to finish before changing videos.");
      return false;
    }
    if (
      session &&
      session.videoId !== videoId &&
      !confirm("This is a different video. The current notes and answers will be cleared. Continue?")
    ) {
      return false;
    }
    activeVideo.current = videoId;
    return true;
  }

  function updateSession(videoId: string, videoUrl: string, change: (s: Session) => Session) {
    setSession((previous) =>
      change(
        previous && previous.videoId === videoId
          ? previous
          : { videoId, videoUrl, notes: null, qa: [] }
      )
    );
  }

  async function generateNotes() {
    const url = youtubeUrl.trim();
    const videoId = videoKey(url);
    if (!url || !canUseVideo(videoId)) return;

    try {
      setLoading(true);
      const notes: Notes = await postJson("/generate-notes", { youtube_url: url });
      updateSession(videoId, url, (s) => ({ ...s, notes }));
    } catch (err) {
      alert(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function askAboutVideo() {
    const url = youtubeUrl.trim();
    const asked = question.trim();
    const videoId = videoKey(url);
    if (!url || !asked || askLoading || !canUseVideo(videoId)) return;

    try {
      setAskLoading(true);
      const data = await postJson("/ask", { youtube_url: url, question: asked });
      const item: QA = { question: asked, answer: data.answer, sources: data.sources ?? [] };
      updateSession(videoId, url, (s) => ({ ...s, qa: [...s.qa, item] }));
      // Empty the box for the next question, unless the user already typed a new one.
      setQuestion((current) => (current.trim() === asked ? "" : current));
    } catch (err) {
      alert(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setAskLoading(false);
    }
  }

  function newVideo() {
    if (session && !confirm("Clear the current notes and answers? Download the PDF first if you need them.")) {
      return;
    }
    setSession(null);
    setYoutubeUrl("");
    setQuestion("");
    window.scrollTo({ top: 0, behavior: "smooth" });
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

      <section className="max-w-5xl mx-auto px-6 py-8">
        <div className="rounded-3xl border border-zinc-800 bg-zinc-900/40 p-8">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-2">
            <h2 className="text-2xl font-bold">Ask about this video</h2>
            {(session || youtubeUrl) && (
              <button
                type="button"
                onClick={newVideo}
                disabled={busy}
                className="rounded-xl border border-zinc-700 px-4 py-2 font-semibold hover:bg-zinc-800 disabled:opacity-50"
              >
                + New video
              </button>
            )}
          </div>
          <p className="text-zinc-400 mb-5">
            Answers use retrieved transcript passages and include timestamps.
          </p>

          {session && session.qa.length > 0 && (
            <div className="mb-7 space-y-6">
              {session.qa.map((item, index) => (
                <div key={index} className="rounded-2xl bg-zinc-950/70 p-5">
                  <h3 className="font-semibold mb-2">{item.question}</h3>
                  <p className="whitespace-pre-wrap leading-7 text-zinc-300">
                    {item.answer.replace(/\*\*/g, "")}
                  </p>
                  {item.sources.length > 0 && !/couldn.t find/i.test(item.answer) && (
                    <details className="mt-3">
                      <summary className="cursor-pointer text-blue-300">Retrieved passages</summary>
                      <ul className="mt-3 space-y-3">
                        {item.sources.map((source, i) => {
                          const seconds = Math.floor((source.start_ms || 0) / 1000);
                          const timestamp = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
                          return (
                            <li key={i} className="text-zinc-300">
                              <a
                                className="text-blue-300 hover:underline"
                                href={`https://youtu.be/${session.videoId}?t=${seconds}`}
                                target="_blank"
                                rel="noreferrer"
                              >
                                {timestamp} ↗
                              </a>
                              <p className="mt-1">{source.text}</p>
                            </li>
                          );
                        })}
                      </ul>
                    </details>
                  )}
                </div>
              ))}
            </div>
          )}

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
              placeholder={session?.qa.length ? "Ask another question…" : "What does the speaker say about…?"}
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
        </div>
      </section>

      {!session && (

        <FeatureCards />

      )}

      {session && (

        <Results
          notes={session.notes}
          qa={session.qa}
          videoUrl={session.videoUrl}
        />

      )}

    </main>

  );

}
