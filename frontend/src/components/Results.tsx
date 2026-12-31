"use client";

import { jsPDF } from "jspdf";

export interface Notes {
  executive_summary: string;
  detailed_notes: string;
  key_takeaways: string[];
}

export interface QA {
  question: string;
  answer: string;
  sources: { start_ms: number | null; text: string }[];
}

interface ResultsProps {
  notes: Notes | null;
  qa: QA[];
  videoUrl: string;
}

// The built-in PDF font cannot draw many special characters.
function plainText(text: string) {
  return (text || "")
    .replace(/\*\*/g, "")
    .replace(/[\u2018\u2019]/g, "'")
    .replace(/[\u201C\u201D]/g, '"')
    .replace(/[\u2010-\u2015]/g, "-")
    .replace(/[\u00A0\u2009\u202F]/g, " ")
    .replace(/[^\n\x20-\x7E\u00A1-\u00FF\u2022]/g, "");
}

export default function Results({
  notes,
  qa,
  videoUrl,
}: ResultsProps) {
  if (!notes && qa.length === 0) return null;

  const downloadPDF = () => {
    const doc = new jsPDF();

    const pageWidth = doc.internal.pageSize.getWidth();
    const margin = 15;
    let y = 20;

    const newPageIfNeeded = (height: number) => {
      if (y + height > 280) {
        doc.addPage();
        y = 20;
      }
    };

    const addTitle = (text: string) => {
      doc.setFont("helvetica", "bold");
      doc.setFontSize(20);
      doc.text(text, pageWidth / 2, y, { align: "center" });
      y += 12;
    };

    const addText = (text: string, size: number, style: "normal" | "bold", gap: number) => {
      doc.setFont("helvetica", style);
      doc.setFontSize(size);

      const lines: string[] = doc.splitTextToSize(
        plainText(text),
        pageWidth - margin * 2
      );

      // Line by line, so long sections continue on the next page.
      lines.forEach((line) => {
        newPageIfNeeded(6);
        doc.text(line, margin, y);
        y += 6;
      });
      y += gap;
    };

    const addHeading = (text: string) => {
      newPageIfNeeded(20);
      addText(text, 15, "bold", 2);
    };

    const addParagraph = (text: string) => addText(text, 11, "normal", 6);

    addTitle("LearnTube Notes");
    addParagraph("Video: " + videoUrl);

    if (notes) {
      addHeading("Executive Summary");
      addParagraph(notes.executive_summary);

      addHeading("Detailed Notes");
      addParagraph(notes.detailed_notes);

      addHeading("Key Takeaways");
      notes.key_takeaways?.forEach((item) => {
        addParagraph("• " + item);
      });
    }

    if (qa.length > 0) {
      addHeading("Questions and Answers");
      qa.forEach((item, index) => {
        newPageIfNeeded(18);
        addText(`Q${index + 1}. ${item.question}`, 11, "bold", 1);
        addParagraph(item.answer);
      });
    }

    doc.save("LearnTube-Notes.pdf");
  };

  const card = "rounded-3xl border border-zinc-800 bg-zinc-900/40 backdrop-blur-xl p-8";

  return (
    <section className="max-w-5xl mx-auto px-6 pb-28 space-y-8">
      {notes && (
        <>
          <div className={card}>
            <h2 className="text-3xl font-bold mb-6">
              Executive Summary
            </h2>

            <p className="leading-8 text-zinc-300">
              {notes.executive_summary}
            </p>
          </div>

          <div className={card}>
            <h2 className="text-3xl font-bold mb-6">
              Detailed Notes
            </h2>

            <p className="leading-8 whitespace-pre-wrap text-zinc-300">
              {notes.detailed_notes}
            </p>
          </div>

          <div className={card}>
            <h2 className="text-3xl font-bold mb-6">
              Key Takeaways
            </h2>

            <ul className="space-y-4 list-disc pl-6 text-zinc-300">
              {notes.key_takeaways?.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>
        </>
      )}

      <div className="flex justify-center">
        <button
          onClick={downloadPDF}
          className="rounded-xl bg-white text-black px-6 py-3 font-semibold hover:bg-zinc-200 transition"
        >
          ⬇ Download PDF
        </button>
      </div>
    </section>
  );
}
