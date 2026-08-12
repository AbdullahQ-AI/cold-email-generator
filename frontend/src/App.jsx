import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import JobDescriptionPanel from "./components/JobDescriptionPanel";
import EmailOutputPanel from "./components/EmailOutputPanel";
import Toast from "./components/Toast";
import { getPortfolio, generateEmail, regenerateEmail } from "./api";

let toastId = 0;

function App() {
  const [projects, setProjects] = useState([]);
  const [initialLoading, setInitialLoading] = useState(true);
  const [result, setResult] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [lastJd, setLastJd] = useState({ jdText: "", tone: "Formal", includeResearch: false });
  const [history, setHistory] = useState([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [toasts, setToasts] = useState([]);

  const showToast = (message, type = "success") => {
    const id = ++toastId;
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 3000);
  };

  useEffect(() => {
    getPortfolio()
      .then((data) => setProjects(data.projects))
      .catch((err) => showToast(err.message, "error"))
      .finally(() => setInitialLoading(false));
  }, []);

  const handleGenerate = async ({ jdText, tone, includeResearch }) => {
    setGenerating(true);
    try {
      const data = await generateEmail(jdText, tone, includeResearch);
      setResult(data);
      setLastJd({ jdText, tone, includeResearch });
      const historyEntry = { ...data, id: Date.now(), jdText, tone, includeResearch };
      setHistory((prev) => [historyEntry, ...prev]);
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setGenerating(false);
    }
  };

  const handleRegenerate = async (instruction) => {
    setRegenerating(true);
    try {
      const data = await regenerateEmail(
        lastJd.jdText,
        lastJd.tone,
        lastJd.includeResearch,
        instruction
      );
      setResult(data);
      const historyEntry = { ...data, id: Date.now(), jdText: lastJd.jdText, tone: lastJd.tone, includeResearch: lastJd.includeResearch };
      setHistory((prev) => [historyEntry, ...prev]);
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setRegenerating(false);
    }
  };

  const handleLoadHistory = (item) => {
    setResult(item);
    setLastJd({ jdText: item.jdText, tone: item.tone, includeResearch: item.includeResearch });
    setSidebarOpen(false);
  };

  const handleDeleteHistory = (id) => {
    setHistory((prev) => prev.filter((h) => h.id !== id));
  };

  return (
<div className="h-screen bg-gradient-to-b from-gray-50 to-purple-50 flex flex-col md:flex-row overflow-hidden">      <Toast toasts={toasts} />

      <Sidebar
        projects={projects}
        onPortfolioChange={setProjects}
        history={history}
        onLoadHistory={handleLoadHistory}
        onDeleteHistory={handleDeleteHistory}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        showToast={showToast}
      />

<main className="flex-1 p-4 md:p-6 flex flex-col gap-4 min-w-0 overflow-y-auto h-full">        <div className="flex items-center gap-3 mb-2">
          <button
            onClick={() => setSidebarOpen(true)}
            className="md:hidden p-2 -ml-2 text-gray-500"
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
              <path d="M4 6h16M4 12h16M4 18h16" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            </svg>
          </button>
          <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-purple-600 to-purple-400 flex items-center justify-center shadow-md flex-shrink-0">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M3 8L10.89 13.26C11.2187 13.4793 11.6049 13.5963 12 13.5963C12.3951 13.5963 12.7813 13.4793 13.11 13.26L21 8M5 19H19C20.1046 19 21 18.1046 21 17V7C21 5.89543 20.1046 5 19 5H5C3.89543 5 3 5.89543 3 7V17C3 18.1046 3.89543 19 5 19Z" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>
          <div className="min-w-0">
            <h1 className="text-xl font-bold text-gray-900">ColdMail AI</h1>
            <p className="text-xs text-gray-400 truncate">Generate personalized cold emails matched to your portfolio</p>
          </div>
        </div>

        {initialLoading && (
          <div className="flex items-center justify-center py-12 text-gray-400 text-sm gap-2">
            <svg className="spinner" width="18" height="18" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="3" strokeOpacity="0.25" />
              <path d="M21 12a9 9 0 0 0-9-9" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
            </svg>
            Loading your workspace...
          </div>
        )}

        {!initialLoading && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 flex-1">
            <JobDescriptionPanel
              onGenerate={handleGenerate}
              generating={generating}
              portfolioEmpty={projects.length === 0}
              showToast={showToast}
            />
            <EmailOutputPanel
              result={result}
              onRegenerate={handleRegenerate}
              regenerating={regenerating}
            />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;