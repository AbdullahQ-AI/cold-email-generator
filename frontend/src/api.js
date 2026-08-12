const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

export function getSessionId() {
  let sessionId = localStorage.getItem("coldmail_session_id");
  if (!sessionId) {
    sessionId = crypto.randomUUID();
    localStorage.setItem("coldmail_session_id", sessionId);
  }
  return sessionId;
}

async function safeFetch(url, options = {}) {
  const headers = {
    ...(options.headers || {}),
    "X-Session-Id": getSessionId(),
  };
  try {
    return await fetch(url, { ...options, headers });
  } catch (err) {
    throw new Error("Cannot reach the server. Please check your connection or try again later.");
  }
}

async function getErrorMessage(res) {
  try {
    const data = await res.json();
    return data.detail || data.error || `Request failed (${res.status})`;
  } catch {
    return `Request failed (${res.status})`;
  }
}

export async function getPortfolio() {
  const res = await safeFetch(`${API_BASE}/portfolio`);
  return res.json();
}

export async function addManualProject(data) {
  const res = await safeFetch(`${API_BASE}/portfolio/manual`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function addGithubProjects(username) {
  const res = await safeFetch(`${API_BASE}/portfolio/github`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username }),
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function addResumeProjects(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await safeFetch(`${API_BASE}/portfolio/resume`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function deleteProject(projectId) {
  const res = await safeFetch(`${API_BASE}/portfolio/${projectId}`, {
    method: "DELETE",
  });
  return res.json();
}

export async function clearPortfolio() {
  const res = await safeFetch(`${API_BASE}/portfolio`, {
    method: "DELETE",
  });
  return res.json();
}

export async function ingestJdUrl(url) {
  const formData = new FormData();
  formData.append("url", url);
  const res = await safeFetch(`${API_BASE}/jd/url`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function ingestJdImage(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await safeFetch(`${API_BASE}/jd/image`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function generateEmail(jdText, tone, includeCompanyResearch) {
  const res = await safeFetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      jd_text: jdText,
      tone,
      include_company_research: includeCompanyResearch,
    }),
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}

export async function regenerateEmail(jdText, tone, includeCompanyResearch, instruction) {
  const res = await safeFetch(`${API_BASE}/regenerate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      jd_text: jdText,
      tone,
      include_company_research: includeCompanyResearch,
      instruction,
    }),
  });
  if (!res.ok) throw new Error(await getErrorMessage(res));
  return res.json();
}