const API_BASE = "http://localhost:8000"; // change if your backend runs elsewhere

document.getElementById("api-base-display").textContent = API_BASE;

let token = localStorage.getItem("rae_token") || null;
let userEmail = localStorage.getItem("rae_email") || "";
let conversation = [];
let agentConfig = null;

const loginScreen = document.getElementById("login-screen");
const app = document.getElementById("app");
const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");

function timeNow() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

/* ---------- Auth ---------- */

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  loginError.textContent = "";
  const email = document.getElementById("login-email").value;
  const password = document.getElementById("login-password").value;

  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ username: email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed");

    token = data.access_token;
    userEmail = email;
    localStorage.setItem("rae_token", token);
    localStorage.setItem("rae_email", email);
    enterApp();
  } catch (err) {
    loginError.textContent = err.message;
  }
});

document.getElementById("logout-btn").addEventListener("click", () => {
  token = null;
  localStorage.removeItem("rae_token");
  localStorage.removeItem("rae_email");
  app.hidden = true;
  loginScreen.hidden = false;
});

async function enterApp() {
  loginScreen.hidden = true;
  app.hidden = false;
  document.getElementById("user-email").textContent = userEmail;
  await loadConfig();
  await loadKpis();
}

/* ---------- Config (agents + quick prompts) ---------- */

async function loadConfig() {
  const res = await fetch("config.json");
  agentConfig = await res.json();

  document.getElementById("brand-name-slot");
  const agentList = document.getElementById("agent-list");
  agentList.innerHTML = "";
  agentConfig.agents.forEach((agent) => {
    const chip = document.createElement("div");
    chip.className = "agent-chip";
    chip.dataset.agentId = agent.id;
    chip.innerHTML = `<span class="agent-title">${agent.label}</span><span class="agent-desc">${agent.description}</span>`;
    agentList.appendChild(chip);
  });

  const quickPrompts = document.getElementById("quick-prompts");
  quickPrompts.innerHTML = "";
  agentConfig.quick_prompts.forEach((prompt) => {
    const btn = document.createElement("button");
    btn.className = "quick-prompt-btn";
    btn.type = "button";
    btn.textContent = prompt;
    btn.addEventListener("click", () => {
      document.getElementById("composer-input").value = prompt;
      document.getElementById("composer-input").focus();
    });
    quickPrompts.appendChild(btn);
  });
}

function highlightAgent(agentId) {
  document.querySelectorAll(".agent-chip").forEach((chip) => {
    chip.classList.toggle("active", chip.dataset.agentId === agentId);
  });
}

/* ---------- KPIs ---------- */

async function loadKpis() {
  const strip = document.getElementById("kpi-strip");
  try {
    const res = await fetch(`${API_BASE}/analytics/executive`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!res.ok) throw new Error();
    const kpi = await res.json();

    const cards = [
      { label: "revenue", value: `$${kpi.revenue.toLocaleString()}` },
      { label: "customers", value: kpi.customers },
      { label: "leads", value: kpi.leads },
      { label: "conversion rate", value: `${kpi.conversion_rate}%` },
      { label: "employees", value: kpi.employees },
      { label: "ai interactions", value: kpi.ai_interactions },
    ];

    strip.innerHTML = cards
      .map((c) => `<div class="kpi"><p class="kpi-label">${c.label}</p><p class="kpi-value">${c.value}</p></div>`)
      .join("");
  } catch {
    strip.innerHTML = `<div class="kpi"><p class="kpi-label">status</p><p class="kpi-value negative">backend unreachable</p></div>`;
  }
}

/* ---------- Chat ---------- */

function appendMessage(role, text, opts = {}) {
  const chatLog = document.getElementById("chat-log");
  const wrap = document.createElement("div");
  wrap.className = `msg msg-${role === "assistant" ? "agent" : "user"}`;

  const meta = document.createElement("div");
  meta.className = "msg-meta";
  const roleLabel = role === "assistant" ? (opts.agentUsed || "RAE").toUpperCase() : "YOU";
  meta.innerHTML = `<span class="msg-agent-tag">${roleLabel}</span><span class="msg-time">${timeNow()}</span>`;

  const body = document.createElement("div");
  body.className = "msg-body";
  if (opts.pending) body.classList.add("pending");
  if (opts.error) body.classList.add("error");
  body.textContent = text;

  wrap.appendChild(meta);
  wrap.appendChild(body);
  chatLog.appendChild(wrap);
  chatLog.scrollTop = chatLog.scrollHeight;
  return body;
}

const composer = document.getElementById("composer");
const input = document.getElementById("composer-input");
const sendBtn = document.getElementById("send-btn");

composer.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  input.style.height = "auto";

  conversation.push({ role: "user", content: text });
  appendMessage("user", text);

  const pending = appendMessage("assistant", "Routing to the right specialist…", { pending: true });
  sendBtn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/orchestrator/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ message: text, history: conversation.slice(0, -1) }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Request failed");

    conversation.push({ role: "assistant", content: data.reply });
    pending.classList.remove("pending");
    pending.textContent = data.reply;
    pending.closest(".msg").querySelector(".msg-agent-tag").textContent = data.agent_used.toUpperCase();
    highlightAgent(data.agent_used);
    loadKpis(); // refresh in case the interaction changed underlying state
  } catch (err) {
    pending.classList.remove("pending");
    pending.classList.add("error");
    pending.textContent = `Couldn't reach RAE: ${err.message}`;
  } finally {
    sendBtn.disabled = false;
  }
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    composer.requestSubmit();
  }
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 140)}px`;
});

document.querySelectorAll("[data-now]").forEach((el) => (el.textContent = timeNow()));

/* ---------- Boot ---------- */

if (token) {
  enterApp();
}
