import { useState } from "react";
import PortfolioTag from "./PortfolioTag";
import Spinner from "./Spinner";
import {
  addManualProject,
  addGithubProjects,
  addResumeProjects,
  deleteProject,
  clearPortfolio,
} from "../api";

export default function Sidebar({ projects, onPortfolioChange, history, onLoadHistory, onDeleteHistory, isOpen, onClose, showToast }) {
  const [activeTab, setActiveTab] = useState("resume");
  const [loading, setLoading] = useState(false);

  const [githubUsername, setGithubUsername] = useState("");
  const [manualName, setManualName] = useState("");
  const [manualTech, setManualTech] = useState("");
  const [manualLink, setManualLink] = useState("");
  const [manualDesc, setManualDesc] = useState("");

  const handleDelete = async (projectId) => {
    if (!window.confirm("Remove this project from your portfolio?")) return;
    try {
      const data = await deleteProject(projectId);
      onPortfolioChange(data.projects);
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleClearAll = async () => {
    if (!window.confirm("Remove ALL projects from your portfolio? This cannot be undone.")) return;
    try {
      const data = await clearPortfolio();
      onPortfolioChange(data.projects);
      showToast("Portfolio cleared.", "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleGithubSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await addGithubProjects(githubUsername);
      onPortfolioChange(data.projects);
      showToast(`Added ${data.added} repositories.`, "success");
      setGithubUsername("");
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setLoading(false);
    }
  };

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    if (!manualTech.trim()) {
      showToast("Tech stack is required.", "error");
      return;
    }
    setLoading(true);
    try {
      const data = await addManualProject({
        name: manualName,
        techstack: manualTech,
        link: manualLink,
        description: manualDesc,
      });
      onPortfolioChange(data.projects);
      showToast(`Added '${manualName || manualTech}'.`, "success");
      setManualName("");
      setManualTech("");
      setManualLink("");
      setManualDesc("");
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setLoading(false);
    }
  };

  const handleResumeUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setLoading(true);
    try {
      const data = await addResumeProjects(file);
      onPortfolioChange(data.projects);
      showToast(`Added ${data.added} project(s) from resume.`, "success");
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteHistoryClick = (id) => {
    if (!window.confirm("Delete this email from history?")) return;
    onDeleteHistory(id);
  };

  const inputClass =
    "text-sm border border-gray-200 rounded-lg px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-purple-200 focus:border-purple-400 transition-all";

  return (
    <>
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/30 z-30 md:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed md:static top-0 left-0 h-full md:h-screen w-72 bg-gray-50 border-r border-gray-100 p-5 flex flex-col gap-5 overflow-y-auto z-40 transition-transform duration-200 ${
          isOpen ? "translate-x-0" : "-translate-x-full"
        } md:translate-x-0`}
      >
        <div className="flex items-center justify-between md:hidden">
          <span className="font-semibold text-gray-800">Menu</span>
          <button onClick={onClose} className="text-gray-400 text-xl leading-none">✕</button>
        </div>

        <div>
          <div className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">
            Your Portfolio
          </div>
          {projects.length > 0 ? (
            <>
              <p className="text-xs text-gray-400 mb-2">{projects.length} project(s) added</p>
              {projects.map((p) => (
                <PortfolioTag key={p.id} project={p} onDelete={handleDelete} />
              ))}
              <button
                onClick={handleClearAll}
                className="w-full mt-2 text-sm border border-gray-200 rounded-lg py-2 hover:border-purple-400 hover:text-purple-600 transition-colors"
              >
                Clear all projects
              </button>
            </>
          ) : (
            <div className="text-center py-8 px-4 border border-dashed border-gray-200 rounded-xl bg-white text-gray-400 text-sm">
              No projects yet.<br />Add some below to get matched links.
            </div>
          )}
        </div>

        <div>
          <div className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">
            Add Projects
          </div>
          <div className="flex gap-1 mb-3 border-b border-gray-200">
            {["resume", "github", "manual"].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-3 py-2 text-sm font-medium capitalize border-b-2 -mb-px transition-colors ${
                  activeTab === tab
                    ? "border-purple-600 text-purple-600"
                    : "border-transparent text-gray-500 hover:text-gray-700"
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {activeTab === "resume" && (
            <label className="flex flex-col items-center justify-center gap-2 border-2 border-dashed border-gray-200 rounded-xl py-6 px-3 cursor-pointer hover:border-purple-400 hover:bg-purple-50/40 transition-colors text-center">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" className="text-gray-400">
                <path d="M12 4v12m0 0l-4-4m4 4l4-4M4 20h16" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              <span className="text-sm text-gray-500">
                {loading ? "Processing..." : "Click to upload resume (PDF)"}
              </span>
              <input
                type="file"
                accept=".pdf"
                onChange={handleResumeUpload}
                disabled={loading}
                className="hidden"
              />
            </label>
          )}

          {activeTab === "github" && (
            <form onSubmit={handleGithubSubmit} className="flex flex-col gap-2">
              <input
                type="text"
                placeholder="GitHub username"
                value={githubUsername}
                onChange={(e) => setGithubUsername(e.target.value)}
                className={inputClass}
              />
              <button
                type="submit"
                disabled={loading}
                className="text-sm bg-white border border-gray-200 rounded-lg py-2.5 hover:border-purple-400 hover:text-purple-600 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {loading && <Spinner />}
                {loading ? "Fetching..." : "Fetch GitHub repos"}
              </button>
            </form>
          )}

          {activeTab === "manual" && (
            <form onSubmit={handleManualSubmit} className="flex flex-col gap-2">
              <input type="text" placeholder="Project name" value={manualName}
                onChange={(e) => setManualName(e.target.value)} className={inputClass} />
              <input type="text" placeholder="Tech stack (e.g. Python, Django)" value={manualTech}
                onChange={(e) => setManualTech(e.target.value)} className={inputClass} />
              <input type="text" placeholder="Link (optional)" value={manualLink}
                onChange={(e) => setManualLink(e.target.value)} className={inputClass} />
              <textarea placeholder="Short description (optional)" value={manualDesc}
                onChange={(e) => setManualDesc(e.target.value)} rows={2}
                className={`${inputClass} resize-none`} />
              <button
                type="submit"
                disabled={loading}
                className="text-sm bg-white border border-gray-200 rounded-lg py-2.5 hover:border-purple-400 hover:text-purple-600 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {loading && <Spinner />}
                ＋ Add project
              </button>
            </form>
          )}
        </div>

        {history.length > 0 && (
          <div>
            <div className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">
              History
            </div>
            <div className="flex flex-col gap-2">
              {history.map((item) => (
                <div
                  key={item.id}
                  className="bg-white border border-gray-100 rounded-lg p-3 hover:shadow-sm transition-shadow"
                >
                  <div className="flex items-start justify-between gap-2">
                    <button
                      onClick={() => onLoadHistory(item)}
                      className="text-sm font-medium text-gray-700 text-left hover:text-purple-600 truncate flex-1"
                    >
                      {item.role}
                    </button>
                    <button
                      onClick={() => handleDeleteHistoryClick(item.id)}
                      className="text-gray-300 hover:text-red-500 text-xs flex-shrink-0"
                    >
                      ✕
                    </button>
                  </div>
                  <p className="text-xs text-gray-400 mt-1 line-clamp-2">
                    {item.email.slice(0, 80)}...
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </aside>
    </>
  );
}