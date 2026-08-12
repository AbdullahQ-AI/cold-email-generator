import { useState } from "react";
import { ingestJdUrl, ingestJdImage } from "../api";
import Spinner from "./Spinner";

export default function JobDescriptionPanel({ onGenerate, generating, portfolioEmpty, showToast }) {
  const [inputMode, setInputMode] = useState("text");
  const [jdText, setJdText] = useState("");
  const [jdUrl, setJdUrl] = useState("");
  const [tone, setTone] = useState("Formal");
  const [includeResearch, setIncludeResearch] = useState(false);
  const [urlLoading, setUrlLoading] = useState(false);
  const [imageLoading, setImageLoading] = useState(false);

  const handleUrlFetch = async () => {
    if (!jdUrl.trim()) return;
    setUrlLoading(true);
    try {
      const data = await ingestJdUrl(jdUrl);
      setJdText(data.jd_text);
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setUrlLoading(false);
    }
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setImageLoading(true);
    try {
      const data = await ingestJdImage(file);
      setJdText(data.jd_text);
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setImageLoading(false);
    }
  };

  const handleGenerateClick = () => {
    onGenerate({ jdText, tone, includeResearch });
  };

  return (
    <div className="bg-white border border-gray-100 rounded-2xl shadow-sm p-5 flex flex-col gap-4 h-full">
      <div className="text-xs font-bold text-gray-400 uppercase tracking-wider">
        Job Description
      </div>

      <div className="inline-flex bg-gray-100 rounded-lg p-1 w-fit">
        {["text", "url", "image"].map((mode) => (
          <button
            key={mode}
            onClick={() => setInputMode(mode)}
            className={`px-4 py-1.5 text-sm font-medium rounded-md transition-all capitalize ${
              inputMode === mode
                ? "bg-white text-purple-600 shadow-sm"
                : "text-gray-500 hover:text-gray-700"
            }`}
          >
            {mode === "text" ? "Paste text" : mode}
          </button>
        ))}
      </div>

      {inputMode === "text" && (
        <textarea
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          placeholder="We are hiring a..."
          className="flex-1 min-h-[220px] border border-gray-200 rounded-xl p-3 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400 resize-none transition-all"
        />
      )}

      {inputMode === "url" && (
        <div className="flex flex-col gap-2">
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="https://..."
              value={jdUrl}
              onChange={(e) => setJdUrl(e.target.value)}
              className="flex-1 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200"
            />
            <button
              onClick={handleUrlFetch}
              disabled={urlLoading}
              className="text-sm bg-gray-100 rounded-lg px-4 hover:bg-gray-200 disabled:opacity-50 flex items-center gap-2"
            >
              {urlLoading && <Spinner />}
              {urlLoading ? "Fetching..." : "Fetch"}
            </button>
          </div>
          {jdText && (
            <textarea
              value={jdText}
              readOnly
              className="min-h-[160px] border border-gray-200 rounded-xl p-3 text-sm bg-gray-50 resize-none"
            />
          )}
        </div>
      )}

      {inputMode === "image" && (
        <div className="flex flex-col gap-2">
          <label className="flex flex-col items-center justify-center gap-2 border-2 border-dashed border-gray-200 rounded-xl py-10 px-3 cursor-pointer hover:border-purple-400 hover:bg-purple-50/40 transition-colors text-center">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" className="text-gray-400">
              <path d="M4 16l4.5-4.5a2 2 0 0 1 2.83 0L16 16m-2-2l1.5-1.5a2 2 0 0 1 2.83 0L20 14M4 8h.01M6 20h12a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            <span className="text-sm text-gray-500">
              {imageLoading ? "Reading image..." : "Click to upload a screenshot"}
            </span>
            <input
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              disabled={imageLoading}
              className="hidden"
            />
          </label>
          {jdText && (
            <textarea
              value={jdText}
              readOnly
              className="min-h-[160px] border border-gray-200 rounded-xl p-3 text-sm bg-gray-50 resize-none"
            />
          )}
        </div>
      )}

      <div>
        <label className="block text-sm text-gray-600 mb-1.5">Tone</label>
        <select
          value={tone}
          onChange={(e) => setTone(e.target.value)}
          className="w-full border border-gray-200 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-purple-200 bg-white"
        >
          <option>Formal</option>
          <option>Friendly</option>
          <option>Concise</option>
        </select>
      </div>

      <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer">
        <input
          type="checkbox"
          checked={includeResearch}
          onChange={(e) => setIncludeResearch(e.target.checked)}
          className="w-4 h-4 accent-purple-600"
        />
        Include company research (web search)
      </label>

      <button
        onClick={handleGenerateClick}
        disabled={generating || !jdText.trim() || portfolioEmpty}
        className="w-full bg-gradient-to-r from-purple-600 to-purple-500 text-white font-semibold rounded-xl py-3 shadow-md hover:shadow-lg hover:from-purple-700 hover:to-purple-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        {generating && <Spinner />}
        {generating ? "Generating..." : "✨ Generate cold email"}
      </button>
      {portfolioEmpty && (
        <p className="text-xs text-amber-600">Add at least one project to your portfolio first.</p>
      )}
    </div>
  );
}