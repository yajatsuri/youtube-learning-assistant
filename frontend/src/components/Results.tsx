"use client";

import { jsPDF } from "jspdf";

interface ResultsProps {
  response: any;
}

export default function Results({
  response,
}: ResultsProps) {
  if (!response) return null;

  const downloadPDF = () => {
    const doc = new jsPDF();

    const pageWidth = doc.internal.pageSize.getWidth();
    const margin = 15;
    let y = 20;

    const addTitle = (text: string) => {
      doc.setFont("helvetica", "bold");
      doc.setFontSize(20);
      doc.text(text, pageWidth / 2, y, { align: "center" });
      y += 12;
    };

    const addHeading = (text: string) => {
      if (y > 260) {
        doc.addPage();
        y = 20;
      }

      doc.setFont("helvetica", "bold");
      doc.setFontSize(15);
      doc.text(text, margin, y);
      y += 8;
    };

    const addParagraph = (text: string) => {
      doc.setFont("helvetica", "normal");
      doc.setFontSize(11);

      const lines = doc.splitTextToSize(
        text || "",
        pageWidth - margin * 2
      );

      if (y + lines.length * 6 > 280) {
        doc.addPage();
        y = 20;
      }

      doc.text(lines, margin, y);
      y += lines.length * 6 + 8;
    };

    addTitle("LearnTube Notes");

    addHeading("Executive Summary");
    addParagraph(response.executive_summary);

    addHeading("Detailed Notes");
    addParagraph(response.detailed_notes);

    addHeading("Key Takeaways");

    response.key_takeaways?.forEach((item: string) => {
      addParagraph("• " + item);
    });

    doc.save("LearnTube-Notes.pdf");
  };

  return (
    <section className="max-w-5xl mx-auto px-6 pb-28 space-y-8">
      <div
        className="
          rounded-3xl
          border
          border-zinc-800
          bg-zinc-900/40
          backdrop-blur-xl
          p-8
        "
      >
        <h2 className="text-3xl font-bold mb-6">
          Executive Summary
        </h2>

        <p className="leading-8 text-zinc-300">
          {response.executive_summary}
        </p>
      </div>

      <div
        className="
          rounded-3xl
          border
          border-zinc-800
          bg-zinc-900/40
          backdrop-blur-xl
          p-8
        "
      >
        <h2 className="text-3xl font-bold mb-6">
          Detailed Notes
        </h2>

        <p className="leading-8 whitespace-pre-wrap text-zinc-300">
          {response.detailed_notes}
        </p>
      </div>

      <div
        className="
          rounded-3xl
          border
          border-zinc-800
          bg-zinc-900/40
          backdrop-blur-xl
          p-8
        "
      >
        <h2 className="text-3xl font-bold mb-6">
          Key Takeaways
        </h2>

        <ul className="space-y-4 list-disc pl-6 text-zinc-300">
          {response.key_takeaways?.map(
            (item: string, index: number) => (
              <li key={index}>{item}</li>
            )
          )}
        </ul>

        <div className="mt-10 flex justify-center">
          <button
            onClick={downloadPDF}
            className="
              rounded-xl
              bg-white
              text-black
              px-6
              py-3
              font-semibold
              hover:bg-zinc-200
              transition
            "
          >
            ⬇ Download PDF
          </button>
        </div>
      </div>
    </section>
  );
}
