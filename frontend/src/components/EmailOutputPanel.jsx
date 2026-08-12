import { useState } from "react";
import Spinner from "./Spinner";

export default function EmailOutputPanel({ result, onRegenerate, regenerating }) {
  const [instruction, setInstruction] = useState("");
  const [showCustomize, setShowCustomize] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (!result) return;
    await navigator.clipboard.writeText(result.email);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([result.email], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "cold_email.txt";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white border border-gray-100 rounded-2xl shadow-sm p-5 flex flex-col gap-4 h-full">
      <div className="text-xs font-bold text-gray-400 uppercase tracking-wider">
        Generated Email
      </div>

      {!result && (
        <div className="flex-1 flex flex-col items-center justify-center text-gray-400 text-sm border border-dashed border-gray-200 rounded-xl py-12">
          <span className="text-2xl mb-2">✉️</span>
          Your generated email will appear here.
        </div>
      )}

      {result && (
        <>
          {result.matched_count > 0 && (
            <span className="inline-block w-fit bg-green-50 text-green-700 text-xs font-semibold px-3 py-1 rounded-full">
              ✓ {result.matched_count} portfolio project(s) matched
            </span>
          )}

          <div className="relative">
            <pre className="whitespace-pre-wrap text-sm bg-gray-50 border border-gray-200 rounded-xl p-4 flex-1 min-h-[300px] max-h-[600px] overflow-y-auto font-mono">
              {result.email}
            </pre>
            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 text-xs bg-white border border-gray-200 rounded-lg px-2.5 py-1.5 hover:border-purple-400 shadow-sm"
            >
              {copied ? "Copied!" : "Copy"}
            </button>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={handleDownload}
              className="text-sm border border-gray-200 rounded-lg py-2.5 hover:border-purple-400 hover:text-purple-600 transition-colors"
            >
              ⬇ Download
            </button>
            <button
              onClick={() => onRegenerate(instruction)}
              disabled={regenerating}
              className="text-sm border border-gray-200 rounded-lg py-2.5 hover:border-purple-400 hover:text-purple-600 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {regenerating && <Spinner />}
              {regenerating ? "Regenerating..." : "🔄 Regenerate"}
            </button>
          </div>

          <button
            onClick={() => setShowCustomize(!showCustomize)}
            className="text-xs text-gray-500 text-left hover:text-purple-600"
          >
            {showCustomize ? "▾" : "▸"} Customize before regenerating
          </button>
          {showCustomize && (
            <input
              type="text"
              placeholder="e.g. Make it shorter, more casual, mention leadership experience"
              value={instruction}
              onChange={(e) => setInstruction(e.target.value)}
              className="text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-purple-200"
            />
          )}
        </>
      )}
    </div>
  );
}