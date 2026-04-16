/**
 * Pitch Visualizer — Frontend App Logic
 * Features: generate, regenerate, story mode, PDF export, image download
 */

const API_BASE = window.location.origin;

let state = {
  storyboardId: null,
  panels: [],
  selectedStyle: "cinematic",
  animMode: false,
  storyIndex: 0,
  inspectorPanelId: null,
};

/* ── Initialization ── */
document.addEventListener("DOMContentLoaded", () => {
  const textarea = document.getElementById("narrative-input");
  const counter = document.getElementById("char-count");

  textarea.addEventListener("input", () => {
    counter.textContent = textarea.value.length;
  });

  // Style selector
  document.querySelectorAll(".style-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".style-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.selectedStyle = btn.dataset.style;
    });
  });
});

/* ── Generate Storyboard ── */
async function generateStoryboard() {
  const narrative = document.getElementById("narrative-input").value.trim();
  const charDesc = document.getElementById("char-desc").value.trim();

  if (!narrative || narrative.length < 20) {
    showError("Please enter a narrative of at least 3–6 sentences.");
    return;
  }

  setLoading(true);
  document.getElementById("storyboard-section").style.display = "none";

  try {
    updateLoadingText("Analyzing narrative...", "Splitting into scenes");
    await sleep(400);
    updateProgress(20);

    updateLoadingText("Enhancing prompts...", "Applying cinematic style tokens");
    await sleep(300);
    updateProgress(40);

    const response = await fetch(`${API_BASE}/api/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: narrative,
        style: state.selectedStyle,
        character_desc: charDesc,
      }),
    });

    updateLoadingText("Generating images...", "Running image synthesis");
    updateProgress(70);

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || "Server error");
    }

    const data = await response.json();
    updateProgress(100);
    await sleep(400);

    state.storyboardId = data.storyboard_id;
    state.panels = data.panels;

    setLoading(false);
    renderStoryboard(data.panels);
  } catch (err) {
    setLoading(false);
    showError(`Generation failed: ${err.message}`);
    console.error(err);
  }
}

/* ── Render Storyboard ── */
function renderStoryboard(panels) {
  const grid = document.getElementById("panels-grid");
  grid.innerHTML = "";

  panels.forEach((panel, i) => {
    const el = createPanelElement(panel, i);
    el.style.animationDelay = `${i * 0.08}s`;
    grid.appendChild(el);
  });

  document.getElementById("storyboard-section").style.display = "block";
  document.getElementById("storyboard-section").scrollIntoView({ behavior: "smooth" });

  // Build story mode dots
  buildStoryDots(panels.length);
}

function createPanelElement(panel, index) {
  const div = document.createElement("div");
  div.className = "panel-item";
  div.id = `panel-${panel.id}`;

  const imgSrc = panel.image_data || "";
  const isPlaceholder = !panel.image_data || panel.is_placeholder;

  div.innerHTML = `
    <div class="panel-number">SCENE ${String(index + 1).padStart(2, "0")}</div>
    <div class="panel-image-wrap" onclick="openInspector('${panel.id}', \`${escapeBacktick(panel.enhanced_prompt)}\`)">
      <img class="panel-image" src="${imgSrc}" alt="Scene ${index + 1}" 
           onerror="this.src='data:image/svg+xml;base64,${getErrorSVG()}'" />
      ${isPlaceholder ? '<div class="panel-placeholder-badge">PLACEHOLDER</div>' : ""}
    </div>
    <div class="panel-footer">
      <p class="panel-caption">${escapeHtml(panel.caption)}</p>
      <div class="panel-actions">
        <button class="panel-btn" onclick="openInspector('${panel.id}', \`${escapeBacktick(panel.enhanced_prompt)}\`)">
          🔍 Prompt
        </button>
        <button class="panel-btn regen-btn" onclick="regeneratePanel('${panel.id}')">
          🔁 Regen
        </button>
        <button class="panel-btn" onclick="downloadPanel('${panel.id}', ${index + 1})">
          ⬇ Save
        </button>
      </div>
    </div>
  `;

  return div;
}

/* ── Regenerate Single Panel ── */
async function regeneratePanel(panelId, customPrompt = null) {
  const panelEl = document.getElementById(`panel-${panelId}`);
  if (!panelEl) return;

  const imgWrap = panelEl.querySelector(".panel-image-wrap");
  const regenBtn = panelEl.querySelector(".regen-btn");

  // Show loading overlay
  const overlay = document.createElement("div");
  overlay.className = "panel-loading-overlay";
  overlay.innerHTML = '<div class="panel-spinner"></div>';
  imgWrap.appendChild(overlay);
  if (regenBtn) regenBtn.disabled = true;

  try {
    const response = await fetch(`${API_BASE}/api/regenerate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        storyboard_id: state.storyboardId,
        panel_id: panelId,
        custom_prompt: customPrompt || "",
      }),
    });

    if (!response.ok) throw new Error("Regeneration failed");
    const data = await response.json();
    const updatedPanel = data.panel;

    // Update state
    const idx = state.panels.findIndex((p) => p.id === panelId);
    if (idx !== -1) state.panels[idx] = updatedPanel;

    // Update DOM
    const img = panelEl.querySelector(".panel-image");
    if (img && updatedPanel.image_data) {
      img.src = updatedPanel.image_data;
    }

    // Flash effect
    imgWrap.style.outline = "2px solid #c9a84c";
    setTimeout(() => (imgWrap.style.outline = ""), 1000);
  } catch (err) {
    showError(`Regen failed: ${err.message}`);
  } finally {
    overlay.remove();
    if (regenBtn) regenBtn.disabled = false;
  }
}

/* ── Story Animation Mode ── */
function toggleAnimation() {
  const viewer = document.getElementById("story-viewer");
  const grid = document.getElementById("panels-grid");
  const btn = document.getElementById("animation-btn");

  state.animMode = !state.animMode;

  if (state.animMode) {
    state.storyIndex = 0;
    viewer.style.display = "block";
    grid.style.display = "none";
    btn.classList.add("active");
    btn.querySelector("span").textContent = "⏹";
    showStoryPanel(0);
  } else {
    exitStoryMode();
  }
}

function exitStoryMode() {
  state.animMode = false;
  document.getElementById("story-viewer").style.display = "none";
  document.getElementById("panels-grid").style.display = "grid";
  const btn = document.getElementById("animation-btn");
  btn.classList.remove("active");
  btn.querySelector("span").textContent = "▶";
}

function storyNav(dir) {
  const newIdx = state.storyIndex + dir;
  if (newIdx < 0 || newIdx >= state.panels.length) return;
  state.storyIndex = newIdx;
  showStoryPanel(newIdx);
}

function showStoryPanel(idx) {
  const panel = state.panels[idx];
  if (!panel) return;

  const display = document.getElementById("story-panel-display");
  display.style.opacity = "0";
  display.style.transition = "opacity 0.4s ease";

  setTimeout(() => {
    display.innerHTML = `
      <img src="${panel.image_data || ""}" alt="Scene ${idx + 1}" 
           style="width:100%;display:block;border:1px solid #2a2a2a;" />
      <p class="story-caption">"${escapeHtml(panel.caption)}"</p>
    `;
    display.style.opacity = "1";
  }, 200);

  // Update dots
  document.querySelectorAll(".story-dot").forEach((dot, i) => {
    dot.classList.toggle("active", i === idx);
  });
}

function buildStoryDots(count) {
  const prog = document.getElementById("story-progress");
  prog.innerHTML = "";
  for (let i = 0; i < count; i++) {
    const dot = document.createElement("div");
    dot.className = "story-dot";
    prog.appendChild(dot);
  }
}

/* ── Prompt Inspector ── */
function openInspector(panelId, prompt) {
  state.inspectorPanelId = panelId;
  document.getElementById("inspector-prompt").value = prompt;
  document.getElementById("prompt-inspector").style.display = "block";
  document.getElementById("prompt-inspector").scrollIntoView({ behavior: "smooth" });
}

function closeInspector() {
  document.getElementById("prompt-inspector").style.display = "none";
  state.inspectorPanelId = null;
}

function applyCustomPrompt() {
  if (!state.inspectorPanelId) return;
  const customPrompt = document.getElementById("inspector-prompt").value.trim();
  closeInspector();
  regeneratePanel(state.inspectorPanelId, customPrompt);
}

/* ── Export Features ── */
async function exportPDF() {
  if (!state.panels.length) return;

  // Use browser print API for PDF export
  const printWin = window.open("", "_blank");
  const panels = state.panels;
  const style = state.selectedStyle;

  let panelHTML = panels
    .map(
      (p, i) => `
    <div class="pdf-panel">
      <div class="pdf-num">Scene ${i + 1}</div>
      <img src="${p.image_data || ""}" alt="Scene ${i + 1}" />
      <p class="pdf-caption">${escapeHtml(p.caption)}</p>
    </div>
  `
    )
    .join("");

  printWin.document.write(`<!DOCTYPE html><html><head>
    <title>Storyboard — ${style.toUpperCase()}</title>
    <style>
      body { font-family: Georgia, serif; background: #fff; margin: 0; padding: 20px; }
      h1 { text-align: center; font-size: 1.4rem; margin-bottom: 24px; text-transform: uppercase; letter-spacing: 0.1em; }
      .pdf-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }
      .pdf-panel { border: 1px solid #ccc; padding: 12px; break-inside: avoid; }
      .pdf-num { font-family: monospace; font-size: 0.7rem; color: #888; margin-bottom: 8px; }
      img { width: 100%; display: block; }
      .pdf-caption { font-size: 0.85rem; line-height: 1.5; margin-top: 10px; color: #333; font-style: italic; }
      @media print { body { padding: 0; } }
    </style></head><body>
    <h1>Storyboard — ${style.toUpperCase()} Style</h1>
    <div class="pdf-grid">${panelHTML}</div>
    <script>window.onload=()=>{window.print();}<\/script>
  </body></html>`);
  printWin.document.close();
}

function exportImages() {
  state.panels.forEach((panel, i) => {
    if (!panel.image_data) return;
    const link = document.createElement("a");
    link.href = panel.image_data;
    link.download = `storyboard-scene-${String(i + 1).padStart(2, "0")}.${panel.image_data.startsWith("data:image/svg") ? "svg" : "jpg"}`;
    link.click();
  });
}

function downloadPanel(panelId, sceneNum) {
  const panel = state.panels.find((p) => p.id === panelId);
  if (!panel || !panel.image_data) return;
  const link = document.createElement("a");
  link.href = panel.image_data;
  link.download = `scene-${String(sceneNum).padStart(2, "0")}.${panel.image_data.startsWith("data:image/svg") ? "svg" : "jpg"}`;
  link.click();
}

/* ── UI Helpers ── */
function setLoading(loading) {
  document.getElementById("loading-section").style.display = loading ? "block" : "none";
  document.getElementById("generate-btn").disabled = loading;
  if (!loading) {
    document.getElementById("progress-fill").style.animation = "none";
  }
}

function updateLoadingText(main, sub) {
  document.getElementById("loading-text").textContent = main;
  document.getElementById("loading-sub").textContent = sub;
}

function updateProgress(pct) {
  const fill = document.getElementById("progress-fill");
  fill.style.animation = "none";
  fill.style.width = pct + "%";
}

function showError(msg) {
  const existing = document.querySelector(".error-toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.className = "error-toast";
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}

function escapeHtml(str) {
  if (!str) return "";
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function escapeBacktick(str) {
  if (!str) return "";
  return str.replace(/`/g, "\\`").replace(/\$/g, "\\$");
}

function getErrorSVG() {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#111"/><text x="256" y="260" text-anchor="middle" fill="#444" font-size="14" font-family="monospace">IMAGE UNAVAILABLE</text></svg>`;
  return btoa(svg);
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

// Allow Enter+Ctrl/Cmd to submit
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") generateStoryboard();
});
