import { Bricolage_Grotesque, Figtree } from "next/font/google";
import "./globals.css";

const head = Bricolage_Grotesque({ variable: "--font-head", subsets: ["latin"] });
const body = Figtree({ variable: "--font-body", subsets: ["latin"] });

export const metadata = {
  title: "LearnTube | YouTube Learning Assistant",
  description: "Generate summaries, detailed notes, and key takeaways from YouTube videos.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${head.variable} ${body.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">
        {children}
        <footer className="py-8 text-center text-zinc-400">
          <p>Made by Yajat Suri, CSE, NSUT</p>
          <p className="mt-2 flex flex-wrap justify-center gap-6">
            <a className="inline-flex items-center gap-2 text-cyan-300 hover:underline" href="https://www.linkedin.com/in/yajat-suri/" target="_blank" rel="noopener noreferrer">
              <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="8" r="4" /><path d="M4 21c0-4 4-6 8-6s8 2 8 6" /></svg>
              LinkedIn
            </a>
            <a className="inline-flex items-center gap-2 text-cyan-300 hover:underline" href="mailto:yajatsuri.work@gmail.com">
              <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="5" width="18" height="14" rx="2" /><path d="M3 7l9 6 9-6" /></svg>
              yajatsuri.work@gmail.com
            </a>
          </p>
        </footer>
      </body>
    </html>
  );
}
