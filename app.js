// ============================================================
// RAE Frontend Application Logic
// Vanilla JS — no build step required.
// ============================================================

const API = "/api";
let TOKEN = localStorage.getItem("rae_token") || null;
let CURRENT_USER = JSON.parse(localStorage.getItem("rae_user") || "null");
let AGENTS = [];
let CONVERSATION_ID = null;

// ---------- helpers ----------
async function api(path, options = {}) {
  const headers = options.headers || {};
  headers["Content-Type"] = "application/json";
  if (TOKEN) headers["Authorization"] = `Bearer ${TOKEN}`;
  const res = await fetch(`${API}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

function show(el) { el.classList.remove("hidden"); }
function hide(el) { el.classList.add("hidden"); }

// ---------- boot ----------
document.addEventListener("DOMContentLoaded", () => {
  if (TOKEN && CURRENT_USER) {
    enterApp();
  }
  document.getElementById("login-form").addEventListener("submit", handleLogin);
  document.getElementById("logout-btn").addEventListener("click", handleLogout);
  document.getElementById("chat-form").addEventListener("submit", handleChatSubmit);
  document.getElementById("doc-form").addEventListener("submit", handleDocUpload);

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });
});

// ---------- auth ----------
async function handleLogin(e) {
  e.preventDefault();
  const username = document.getElementById("login-username").value.trim();
  const password = document.getElementById("login-password").value;
  const errEl = document.getElementById("login-error");
  errEl.textContent = "";
  try {
    const data = await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    TOKEN = data.token;
    CURRENT_USER = data.user;
    localStorage.setItem("rae_token", TOKEN);
    localStorage.setItem("rae_user", JSON.stringify(CURRENT_USER));
    enterApp();
  } catch (err) {
    errEl.textContent = err.message;
  }
}

function handleLogout() {
  TOKEN = null;
  CURRENT_USER = null;
  localStorage.removeItem("rae_token");
  localStorage.removeItem("rae_user");
  hide(document.getElementById("app"));
  show(document.getElementById("login-screen"));
}

async function enterApp() {
  hide(document.getElementById("login-screen"));
  show(document.getElementById("app"));

  const badge = document.getElementById("user-badge");
  badge.innerHTML = `${CURRENT_USER.username} <span class="role-tag">${CURRENT_USER.role}</span>`;

  await loadAgents();
  await loadDashboard();

  if (CURRENT_USER.role !== "admin") {
    document.querySelector('.nav-item[data-view="admin"]').style.display = "none";
  } else {
    loadAdminUsers();
  }
}

// ---------- navigation ----------
function switchView(view) {
  document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.getElementById(`view-${view}`).classList.add("active");

  if (view === "dashboard") loadDashboard();
  if (view === "documents") loadDocuments();
  if (view === "admin") loadAdminUsers();
}

// ---------- dashboard ----------
async function loadDashboard() {
  try {
    const stats = await api("/dashboard/stats");
    document.getElementById("stat-conversations").textContent = stats.total_conversations;
    document.getElementById("stat-messages").textContent = stats.total_messages;
    document.getElementById("stat-documents").textContent = stats.total_documents;
    document.getElementById("stat-agents").textContent = stats.agents_available;

    const bars = document.getElementById("agent-usage-bars");
    bars.innerHTML = "";
    const maxUsage = Math.max(1, ...stats.agent_usage.map((a) => a.n));
    if (stats.agent_usage.length === 0) {
      bars.innerHTML = `<div class="chat-empty" style="margin:0;">No agent activity yet — try the Agent Chat tab.</div>`;
    }
    stats.agent_usage.forEach((row) => {
      const agent = AGENTS.find((a) => a.id === row.agent_id);
      const label = agent ? `${agent.icon} ${agent.name}` : row.agent_id;
      const pct = Math.round((row.n / maxUsage) * 100);
      const div = document.createElement("div");
      div.className = "usage-row";
      div.innerHTML = `<span>${label}</span><span class="usage-track"><span class="usage-fill" style="width:${pct}%"></span></span><span>${row.n}</span>`;
      bars.appendChild(div);
    });

    const health = await api("/health");
    const statusEl = document.getElementById("llm-status");
    if (health.llm_configured) {
      statusEl.innerHTML = `<span class="status-dot ok"></span> Connected to Claude — agents are generating live responses.`;
    } else {
      statusEl.innerHTML = `<span class="status-dot warn"></span> Demo mode — set ANTHROPIC_API_KEY on the backend to enable live LLM responses.`;
    }
  } catch (err) {
    console.error(err);
  }
}

// ---------- agents ----------
async function loadAgents() {
  const data = await api("/agents");
  AGENTS = data.agents;

  const select = document.getElementById("agent-select");
  select.innerHTML = '<option value="">Auto-select agent</option>';
  AGENTS.forEach((a) => {
    const opt = document.createElement("option");
    opt.value = a.id;
    opt.textContent = `${a.icon} ${a.name}`;
    select.appendChild(opt);
  });

  const grid = document.getElementById("agent-grid");
  grid.innerHTML = "";
  AGENTS.forEach((a) => {
    const card = document.createElement("div");
    card.className = "agent-card";
    card.style.setProperty("--card-color", a.color);
    card.innerHTML = `
      <div class="agent-card-title">${a.icon} ${a.name}</div>
      <div class="agent-card-dept">${a.department}</div>
      <div class="agent-card-desc">${a.description}</div>
    `;
    grid.appendChild(card);
  });
}

// ---------- chat ----------
async function handleChatSubmit(e) {
  e.preventDefault();
  const input = document.getElementById("chat-input");
  const message = input.value.trim();
  if (!message) return;
  input.value = "";

  const chatWindow = document.getElementById("chat-window");
  const emptyState = chatWindow.querySelector(".chat-empty");
  if (emptyState) emptyState.remove();

  appendMessage("user", message);

  const agentId = document.getElementById("agent-select").value || null;

  const thinkingEl = appendMessage("agent-thinking", "Routing to the right agent…");

  try {
    const data = await api("/chat", {
      method: "POST",
      body: JSON.stringify({ message, agent_id: agentId, conversation_id: CONVERSATION_ID }),
    });
    CONVERSATION_ID = data.conversation_id;
    thinkingEl.remove();
    appendMessage("agent", data.answer, data.agent, data.sources);
    loadDashboard();
  } catch (err) {
    thinkingEl.remove();
    appendMessage("agent", `⚠️ ${err.message}`, { name: "System", icon: "⚠️", color: "#B91C1C" });
  }
}

function appendMessage(role, text, agent = null, sources = []) {
  const chatWindow = document.getElementById("chat-window");
  const div = document.createElement("div");

  if (role === "user") {
    div.className = "msg msg-user";
    div.textContent = text;
  } else if (role === "agent-thinking") {
    div.className = "msg msg-agent";
    div.style.opacity = "0.6";
    div.textContent = text;
  } else {
    div.className = "msg msg-agent";
    const label = document.createElement("div");
    label.className = "msg-agent-label";
    label.style.color = agent?.color || "#333";
    label.textContent = `${agent?.icon || ""} ${agent?.name || "Agent"}`;
    div.appendChild(label);
    const body = document.createElement("div");
    body.textContent = text;
    div.appendChild(body);
    if (sources && sources.length) {
      const src = document.createElement("div");
      src.className = "msg-sources";
      src.textContent = "Sources: " + sources.map((s) => s.filename).join(", ");
      div.appendChild(src);
    }
  }
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return div;
}

// ---------- documents ----------
async function loadDocuments() {
  const data = await api("/documents");
  const tbody = document.querySelector("#doc-table tbody");
  tbody.innerHTML = "";
  data.documents.forEach((d) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${d.filename}</td><td>${d.chars.toLocaleString()} chars</td>`;
    tbody.appendChild(tr);
  });
}

async function handleDocUpload(e) {
  e.preventDefault();
  const filename = document.getElementById("doc-name").value.trim();
  const category = document.getElementById("doc-category").value.trim();
  const content = document.getElementById("doc-content").value.trim();
  if (!filename || !content) return;

  await api("/documents/upload", {
    method: "POST",
    body: JSON.stringify({ filename, content, category }),
  });

  document.getElementById("doc-name").value = "";
  document.getElementById("doc-content").value = "";
  await loadDocuments();
  await loadDashboard();
}

// ---------- admin ----------
async function loadAdminUsers() {
  const errEl = document.getElementById("admin-error");
  errEl.textContent = "";
  try {
    const data = await api("/admin/users");
    const tbody = document.querySelector("#user-table tbody");
    tbody.innerHTML = "";
    data.users.forEach((u) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${u.username}</td><td>${u.role}</td><td>${u.department || "—"}</td>`;
      tbody.appendChild(tr);
    });
  } catch (err) {
    errEl.textContent = err.message;
  }
}
