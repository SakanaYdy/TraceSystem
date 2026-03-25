const FEATURE_CATALOG_PATH = "../output/feature_catalog.json";
const FEATURE_CHAINS_BUNDLE_PATH = "../output/feature_chains_bundle.md";
const RISK_REPORT_PATH = "../output/risk_report.json";
const UNUSED_REPORT_PATH = "../output/unused_report.json";
const DFG_EDGES_PATH = "../output/dfg_edges.json";
const CFG_EDGES_PATH = "../output/cfg_edges.json";
const KG_PATH = "../output/knowledge_graph.json";
const NODE_INDEX_PATH = "../output/node_index.json";
const CALL_GRAPH_PATH = "../output/call_graph_edges_v2.json";
const API_BASE = "http://localhost:8080/api";
const DEFAULT_CHAT_SESSION_ID = "default";

const state = {
  catalog: null,
  chainsIndex: null,
  chainRecords: [],
  riskData: null,
  unusedData: null,
  filteredFeatureIds: [],
  activeFeatureId: null,
  rootDirHandle: null,
  openedFileCache: new Map(),
  rootFileIndexHandle: null,
  rootFileEntries: [],
  rootFilesByName: new Map(),
  activeRecordId: localStorage.getItem("activeRecordId") || "",
  chatSessionId: DEFAULT_CHAT_SESSION_ID,
  ragProjects: [],
  chatMessages: [],
  ragBusy: false,
  historyPollTimer: null,
  iterationDocs: [],
  activeIterationPath: "",
  config: {
    apiKey: localStorage.getItem("apiKey") || "",
    demoPath: localStorage.getItem("demoPath") || "d:\\nju\\源代码解析\\SourceCode\\test\\smartplanner"
  }
};

const els = {
  searchInput: document.getElementById("searchInput"),
  screenSelect: document.getElementById("screenSelect"),
  resetFiltersBtn: document.getElementById("resetFiltersBtn"),

  listStatus: document.getElementById("listStatus"),
  itemsList: document.getElementById("itemsList"),

  featureMeta: document.getElementById("featureMeta"),
  chainPanel: document.getElementById("chainPanel"),
  
  metricFeatureCount: document.getElementById("metricFeatureCount"),
  metricScreenCount: document.getElementById("metricScreenCount"),
  metricChainCount: document.getElementById("metricChainCount"),

  pickRootBtn: document.getElementById("pickRootBtn"),
  fsStatus: document.getElementById("fsStatus"),
  codePath: document.getElementById("codePath"),
  codePre: document.getElementById("codePre"),
  codeBlock: document.getElementById("codeBlock"),
  
  settingsBtn: document.getElementById("settingsBtn"),
  settingsModal: document.getElementById("settingsModal"),
  saveSettingsBtn: document.getElementById("saveSettingsBtn"),
  apiKeyInput: document.getElementById("apiKeyInput"),
  demoPathInput: document.getElementById("demoPathInput"),

  uploadZone: document.getElementById("uploadZone"),
  fileInput: document.getElementById("fileInput"),

  ragProjectList: document.getElementById("ragProjectList"),
  ragProjectHint: document.getElementById("ragProjectHint"),
  ragActiveProject: document.getElementById("ragActiveProject"),
  chatMessages: document.getElementById("chatMessages"),
  chatEvidence: document.getElementById("chatEvidence"),
  chatInput: document.getElementById("chatInput"),
  chatSendBtn: document.getElementById("chatSendBtn"),
  chatResetBtn: document.getElementById("chatResetBtn"),

  historyList: document.getElementById("historyList"),

  traceInput: document.getElementById("traceInput"),
  traceBtn: document.getElementById("traceBtn"),
  traceResults: document.getElementById("traceResults"),

  iterationList: document.getElementById("iterationList"),
  iterationContent: document.getElementById("iterationContent"),
  iterationPath: document.getElementById("iterationPath"),

  statCfgCount: document.getElementById("statCfgCount"),
  statDfgCount: document.getElementById("statDfgCount"),
  statKgNodes: document.getElementById("statKgNodes"),
  kgList: document.getElementById("kgList"),
  cfgList: document.getElementById("cfgList"),
  dfgList: document.getElementById("dfgList"),
  graphLayoutSelect: document.getElementById("graphLayoutSelect"),
  graphFeatureSelect: document.getElementById("graphFeatureSelect"),
  graphDepthSelect: document.getElementById("graphDepthSelect"),
  graphApplyBtn: document.getElementById("graphApplyBtn"),
  resetZoomBtn: document.getElementById("resetZoomBtn"),
  graphDetails: document.getElementById("graphDetails"),
};

let cyInstance = null;
let nodeIndexCache = {};
let graphRuntime = {
  callEdges: [],
  allMethods: new Set(),
  adjacency: new Map(),
  reverseAdjacency: new Map(),
  featureById: new Map(),
};

let detailRuntime = {
  chainItems: [],
  chainSections: [],
  activeChainKey: "",
};

function escapeHtml(text) {
  if (text === null || text === undefined) return "";
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function parseHashRoute() {
  const raw = location.hash || "#/home";
  const match = raw.match(/^#\/([^?]+)(?:\?(.*))?$/);
  if (!match) return { page: "home", query: new URLSearchParams() };
  return { page: match[1], query: new URLSearchParams(match[2] || "") };
}

function setActiveRecordId(id) {
  const normalized = String(id || "").trim();
  state.activeRecordId = normalized;
  if (normalized) {
    localStorage.setItem("activeRecordId", normalized);
  } else {
    localStorage.removeItem("activeRecordId");
  }
}

function setActiveNav(page) {
  document.querySelectorAll(".nav__item").forEach(el => {
    const href = el.getAttribute("href");
    if (href && href.includes(`#/${page}`)) {
      el.classList.add("nav__item--active");
    } else {
      el.classList.remove("nav__item--active");
    }
  });
}

function stopHistoryPolling() {
  if (state.historyPollTimer) {
    clearTimeout(state.historyPollTimer);
    state.historyPollTimer = null;
  }
}

function scheduleHistoryPolling(delayMs = 3000) {
  stopHistoryPolling();
  state.historyPollTimer = setTimeout(async () => {
    const records = await loadHistory();
    const hasRunning = Array.isArray(records) && records.some(r => ["pending", "analyzing"].includes(String(r.status || "")));
    if (parseHashRoute().page === "history" && hasRunning) {
      scheduleHistoryPolling(3000);
      return;
    }

    if (parseHashRoute().page === "history") {
      await loadRagProjects();
    }
    stopHistoryPolling();
  }, Math.max(500, delayMs));
}

// Data Loading
async function loadData() {
  try {
    const [catRes, chainsRes] = await Promise.all([
      fetch(FEATURE_CATALOG_PATH),
      fetch(FEATURE_CHAINS_BUNDLE_PATH)
    ]);

    if (!catRes.ok) throw new Error("Catalog load failed");
    state.catalog = await catRes.json();
    
    if (chainsRes.ok) {
      const text = await chainsRes.text();
      const parsedChains = parseChainsBundle(text);
      state.chainsIndex = parsedChains.map;
      state.chainRecords = parsedChains.records;
    }

    updateMetrics();
    populateScreenFilter();
    
  } catch (e) {
    console.error("Load error:", e);
    if (els.listStatus) els.listStatus.textContent = "数据加载失败: " + e.message;
  }
}

async function loadRiskData() {
  if (state.riskData) return;
  try {
    const res = await fetch(RISK_REPORT_PATH);
    if (res.ok) {
      state.riskData = await res.json();
    }
  } catch (e) {
    console.warn("Failed to load risk data", e);
  }
}

function parseChainsBundle(text) {
  const map = new Map();
  const records = [];
  const parts = text.split(/^## /m);
  for (const part of parts) {
    if (!part.trim()) continue;
    const firstLineEnd = part.indexOf('\n');
    const id = part.substring(0, firstLineEnd).trim();
    const content = part.substring(firstLineEnd).trim();
    map.set(id, content);

    const title = id.replace(/^\d+\.\s*/, "").trim();
    const screenMatch = content.match(/- Screen:\s+`([^`]+)`/);
    const anchorMatches = [...content.matchAll(/- 触发锚点:\s+\[([^\]]+)\]/g)].map(match => String(match[1] || "").trim());
    const uiMatch = content.match(/- UI: .*?\/\s+`([^`]+)`\s*$/m);
    records.push({
      id,
      title,
      content,
      screen: screenMatch ? String(screenMatch[1] || "").trim() : "",
      anchors: anchorMatches,
      uiText: uiMatch ? String(uiMatch[1] || "").trim() : "",
    });
  }
  return { map, records };
}

function getChainMarkdownForFeature(feature) {
  if (!feature || !state.chainRecords.length) return null;

  const featureName = String(feature.name || "").trim();
  const featureScreen = String(feature.screen || "").trim();
  const featureAnchors = (feature.anchors || []).map(a => String(a || "").replace(/#.+$/, "").trim()).filter(Boolean);

  let bestRecord = null;
  let bestScore = -1;
  for (const record of state.chainRecords) {
    let score = 0;
    if (record.title === featureName) score += 10;
    else if (record.title && featureName && (record.title.includes(featureName) || featureName.includes(record.title))) score += 6;

    if (record.screen && featureScreen && record.screen === featureScreen) score += 5;

    const recordAnchors = (record.anchors || []).map(a => String(a || "").replace(/#.+$/, "").trim());
    for (const anchor of featureAnchors) {
      if (recordAnchors.includes(anchor)) score += 8;
      else if (record.content && record.content.includes(anchor)) score += 4;
    }

    if (score > bestScore) {
      bestScore = score;
      bestRecord = record;
    }
  }

  return bestScore > 0 ? bestRecord.content : null;
}

function parseMethodAnchor(anchor) {
  const value = String(anchor || "").trim();
  const clean = value.replace(/#.+$/, "");
  const parts = clean.split(".");
  if (parts.length < 2) {
    return {
      raw: value,
      clean,
      className: clean,
      methodName: "",
      displayName: clean,
      fileCandidates: [],
      searchTerms: [clean],
    };
  }

  const methodName = parts.pop() || "";
  const className = parts.join(".");
  const shortClass = className.split(".").pop() || className;
  return {
    raw: value,
    clean,
    className,
    methodName,
    displayName: `${shortClass}.${methodName}`,
    fileCandidates: [`${shortClass}.java`, `${shortClass}.kt`],
    searchTerms: [
      `${methodName}(`,
      `${shortClass}.${methodName}`,
      clean,
    ],
  };
}

function parseSourceLink(url) {
  const value = String(url || "").trim();
  const lineMatch = value.match(/#L(\d+)/i);
  let pathPart = value.replace(/^file:\/\//i, "").replace(/#L\d+/i, "");
  pathPart = decodeURIComponent(pathPart).replace(/\//g, "\\");
  return {
    path: pathPart,
    line: lineMatch ? Number(lineMatch[1]) : null,
  };
}

function parseChainMarkdown(chainMd, feature) {
  const sections = [];
  const items = [];
  if (!chainMd) return { sections, items };

  let current = { title: "调用链", items: [] };
  sections.push(current);
  const lines = String(chainMd).split(/\r?\n/);

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) continue;

    if (line.startsWith("### ")) {
      current = { title: line.replace(/^###\s+/, ""), items: [] };
      sections.push(current);
      continue;
    }

    if (!line.startsWith("- ")) continue;
    const matches = [...line.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)];
    if (!matches.length) continue;

    const parsedNodes = matches.map((match, idx) => {
      const label = String(match[1] || "").trim();
      const link = String(match[2] || "").trim();
      const source = parseSourceLink(link);
      const methodInfo = parseMethodAnchor(label.includes(".") ? label : `${feature?.screen || ""}.${label}`);
      const key = `${methodInfo.clean || label}|${source.line || idx}`;
      return {
        key,
        label: methodInfo.displayName || label,
        fullLabel: label,
        path: source.path,
        line: source.line,
        searchTerms: methodInfo.searchTerms,
        fileCandidates: methodInfo.fileCandidates,
        methodInfo,
      };
    });

    current.items.push(parsedNodes);
    items.push(...parsedNodes);
  }

  return { sections, items };
}

function buildFeatureTargets(feature, chainData) {
  const targets = [];
  const seen = new Set();

  const pushTarget = (target) => {
    const key = `${target.path || ""}|${target.line || ""}|${(target.searchTerms || []).join("|")}`;
    if (seen.has(key)) return;
    seen.add(key);
    targets.push(target);
  };

  for (const anchor of feature?.anchors || []) {
    const info = parseMethodAnchor(anchor);
    pushTarget({
      key: info.clean,
      label: info.displayName,
      path: "",
      line: null,
      searchTerms: info.searchTerms,
      fileCandidates: info.fileCandidates,
    });
  }

  for (const item of chainData.items || []) {
    pushTarget(item);
  }

  const layoutFile = feature?.ui_evidence?.layout_file;
  if (layoutFile) {
    pushTarget({
      key: `layout:${layoutFile}`,
      label: `${feature.name} 布局`,
      path: layoutFile,
      line: null,
      searchTerms: [String(feature?.ui_evidence?.view_id || "")].filter(Boolean),
      fileCandidates: [],
    });
  }

  return targets;
}

async function loadSourceContent(target) {
  const recordId = state.activeRecordId;
  if (!recordId) {
    if (els.fsStatus) els.fsStatus.textContent = "请先从历史任务进入对应项目";
    return;
  }

  const candidates = [];
  if (target?.path) candidates.push(target.path);
  for (const candidate of target?.fileCandidates || []) {
    if (candidate) candidates.push(candidate);
  }

  let loaded = null;
  for (const candidate of candidates) {
    const cacheKey = `${recordId}:${candidate}`;
    if (state.openedFileCache.has(cacheKey)) {
      loaded = state.openedFileCache.get(cacheKey);
      break;
    }
    try {
      const res = await fetch(`${API_BASE}/source/${encodeURIComponent(recordId)}?path=${encodeURIComponent(candidate)}`);
      if (!res.ok) continue;
      const data = await res.json();
      loaded = data;
      state.openedFileCache.set(cacheKey, data);
      break;
    } catch {
      // Try next candidate.
    }
  }

  if (!loaded) {
    if (els.codePath) els.codePath.textContent = "未找到对应源码文件";
    if (els.codeBlock) els.codeBlock.textContent = "无法定位该功能对应的源码文件，请确认当前项目已分析完成。";
    return;
  }

  if (els.fsStatus) els.fsStatus.textContent = `已定位: ${loaded.path.split(/[/\\]/).pop()}`;
  renderCodeWithHighlight(loaded.path, loaded.content || "", target);
}

function findHighlightLines(lines, target) {
  const hits = new Set();
  if (target?.line) {
    hits.add(Number(target.line));
  }

  const searchTerms = (target?.searchTerms || []).filter(Boolean);
  if (!hits.size && searchTerms.length) {
    for (let i = 0; i < lines.length; i += 1) {
      const line = lines[i];
      if (searchTerms.some(term => line.includes(term))) {
        hits.add(i + 1);
        break;
      }
    }
  }

  return hits;
}

function renderCodeWithHighlight(path, content, target) {
  if (els.codePath) els.codePath.textContent = path || "";
  const lines = String(content || "").split(/\r?\n/);
  const highlightLines = findHighlightLines(lines, target);
  const activeLine = highlightLines.size ? Math.min(...highlightLines) : 1;

  if (!els.codeBlock) return;
  els.codeBlock.innerHTML = lines.map((line, idx) => {
    const lineNo = idx + 1;
    const classes = ["code-line"];
    if (highlightLines.has(lineNo)) classes.push("code-line--highlight");
    if (lineNo === activeLine) classes.push("code-line--anchor");
    return `<span class="${classes.join(" ")}" data-line="${lineNo}"><span style="display:inline-block; width:56px; color:#94a3b8; user-select:none;">${lineNo}</span>${escapeHtml(line || " ")}</span>`;
  }).join("");
}

function renderChainSections(chainData) {
  if (!els.chainPanel) return;
  if (!chainData.sections.length) {
    els.chainPanel.innerHTML = '<div class="muted">暂无调用链数据</div>';
    return;
  }

  els.chainPanel.innerHTML = chainData.sections.map(section => {
    const rows = section.items.map(nodes => {
      return `
        <div class="chain-node-row" style="display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:10px;">
          ${nodes.map((node, index) => {
            const active = detailRuntime.activeChainKey === node.key ? "chain-node--active" : "";
            return `
              <div class="chain-node ${active}" onclick="selectChainNode('${escapeHtml(node.key)}')">
                <span>${escapeHtml(node.label)}</span>
              </div>
              ${index < nodes.length - 1 ? '<span style="color:#94a3b8; font-size:12px;">→</span>' : ''}
            `;
          }).join("")}
        </div>
      `;
    }).join("");
    return `
      <div class="chain-section">
        <div class="chain-section-title">${escapeHtml(section.title)}</div>
        ${rows || '<div class="muted">暂无链路</div>'}
      </div>
    `;
  }).join("");
}

// Rendering
function updateMetrics() {
  if (!state.catalog) return;
  const features = state.catalog.features || [];
  if (els.metricFeatureCount) els.metricFeatureCount.textContent = features.length;
  
  const screens = new Set(features.map(f => f.screen).filter(Boolean));
  if (els.metricScreenCount) els.metricScreenCount.textContent = screens.size;
  
  if (els.metricChainCount) els.metricChainCount.textContent = state.chainRecords?.length ? state.chainRecords.length : "-";
}

function populateScreenFilter() {
  if (!els.screenSelect || !state.catalog) return;
  const screens = new Set(state.catalog.features.map(f => f.screen).filter(Boolean));
  const sorted = Array.from(screens).sort();
  
  els.screenSelect.innerHTML = '<option value="">全部屏幕</option>' + 
    sorted.map(s => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join("");
    
  els.screenSelect.addEventListener("change", applyFilters);
}

function applyFilters() {
  if (!state.catalog) return;
  const search = (els.searchInput.value || "").toLowerCase();
  const screen = els.screenSelect.value;
  
  state.filteredFeatureIds = state.catalog.features
    .filter(f => {
      const matchSearch = !search || f.name.toLowerCase().includes(search) || (f.id && f.id.toLowerCase().includes(search));
      const matchScreen = !screen || f.screen === screen;
      return matchSearch && matchScreen;
    })
    .map(f => f.id);
    
  renderList();
}

function renderList() {
  if (!els.itemsList) return;
  
  if (state.filteredFeatureIds.length === 0) {
    els.itemsList.innerHTML = '<div class="muted" style="padding:16px;">无匹配项</div>';
    return;
  }
  
  const html = state.filteredFeatureIds.map(fid => {
    const f = state.catalog.features.find(x => x.id === fid);
    const active = f.id === state.activeFeatureId ? "list-item--active" : "";
    return `
      <div class="list-item ${active}" onclick="selectFeature('${f.id}')">
        <div class="list-item__title">${escapeHtml(f.name)}</div>
        <div class="list-item__meta">
          ${f.screen ? `<span class="pill">${escapeHtml(f.screen)}</span>` : ""}
          <span class="pill pill--info">${f.type || "feature"}</span>
        </div>
      </div>
    `;
  }).join("");
  
  els.itemsList.innerHTML = html;
}

window.selectFeature = (id) => {
  state.activeFeatureId = id;
  renderList(); // update active state
  renderDetail(id);
};

function ensureDefaultSelection() {
  if (state.filteredFeatureIds.length > 0 && !state.activeFeatureId) {
    selectFeature(state.filteredFeatureIds[0]);
  }
}

function renderDetail(id) {
  const f = state.catalog.features.find(x => x.id === id);
  if (!f) return;
  const chainMd = getChainMarkdownForFeature(f);
  const chainData = parseChainMarkdown(chainMd, f);
  const featureTargets = buildFeatureTargets(f, chainData);
  detailRuntime.chainItems = featureTargets;
  detailRuntime.chainSections = chainData.sections;
  detailRuntime.activeChainKey = featureTargets[0]?.key || "";
  
  // Render Meta
  if (els.featureMeta) {
    els.featureMeta.innerHTML = `
      <h2 style="margin-top:0">${escapeHtml(f.name)}</h2>
      <p>${escapeHtml(f.description || "无描述")}</p>
      <div style="margin-top:12px">
        <strong>ID:</strong> <code style="font-size:12px">${f.id}</code>
      </div>
      ${f.ui_evidence?.layout_file ? `
        <div style="margin-top:12px">
          <strong>布局文件:</strong> <span style="font-family:var(--mono); font-size:12px;">${escapeHtml(String(f.ui_evidence.layout_file).split(/[/\\]/).pop())}</span>
        </div>
      ` : ""}
      ${f.anchors && f.anchors.length ? `
        <div style="margin-top:12px">
          <strong>Anchors:</strong>
          <ul style="margin:4px 0; padding-left:20px; font-size:13px; font-family:var(--mono)">
            ${f.anchors.map(a => `<li>${escapeHtml(a)}</li>`).join("")}
          </ul>
        </div>
      ` : ""}
    `;
  }
  
  // Render Chain
  renderChainSections(chainData);

  if (featureTargets.length) {
    loadSourceContent(featureTargets[0]);
  } else {
    if (els.codePath) els.codePath.textContent = "未定位源码";
    if (els.codeBlock) els.codeBlock.textContent = "当前功能没有可定位的源码锚点。";
  }
}

window.selectChainNode = (key) => {
  const target = detailRuntime.chainItems.find(item => item.key === key);
  if (!target) return;
  detailRuntime.activeChainKey = key;
  renderChainSections({ sections: detailRuntime.chainSections });
  loadSourceContent(target);
};

// Filters wiring
function wireFilters() {
  if (els.searchInput) els.searchInput.addEventListener("input", applyFilters);
  if (els.resetFiltersBtn) els.resetFiltersBtn.addEventListener("click", () => {
    els.searchInput.value = "";
    els.screenSelect.value = "";
    applyFilters();
  });
}

// File System / Code Viewer (Simplified for recovery)
async function pickRootDirectory() {
  try {
    const handle = await window.showDirectoryPicker();
    state.rootDirHandle = handle;
    if (els.fsStatus) els.fsStatus.textContent = `已加载: ${handle.name}`;
    // Indexing logic omitted for brevity in recovery
  } catch (e) {
    console.error(e);
  }
}

// Views
function renderRiskView() {
  const panel = document.getElementById("globalRiskPanel");
  const moduleList = document.getElementById("moduleRiskList");
  if (!panel || !moduleList) return;
  
  if (!state.riskData) {
    panel.innerHTML = '<div class="muted">暂无风险分析数据</div>';
    moduleList.innerHTML = '';
    return;
  }

  const risks = state.riskData.global_risks || [];
  if (risks.length === 0) {
    panel.innerHTML = '<div class="pill pill--ok">无全局高危风险</div>';
  } else {
    panel.innerHTML = risks.map(r => `<div class="list-item" style="color: var(--danger); font-weight: 500;">⚠️ ${escapeHtml(r)}</div>`).join("");
  }

  moduleList.innerHTML = (state.riskData.modules || []).map(mod => {
    const riskyComps = mod.risky_components || [];
    if (riskyComps.length === 0) return "";
    
    return `
      <div class="card" style="margin-bottom: 16px;">
        <div class="card__header">
          <span>模块: ${escapeHtml(mod.name)}</span>
          <span class="pill pill--warn">${riskyComps.length} 个风险组件</span>
        </div>
        <div class="list">
          ${riskyComps.map(comp => `
            <div class="list-item">
              <div class="list-item__title">${escapeHtml(comp.name)}</div>
              <div class="list-item__meta">
                <span class="pill">${escapeHtml(comp.type)}</span>
                <span class="pill pill--warn">Risk Score: ${comp.score}</span>
              </div>
              <div style="margin-top: 8px; font-size: 12px; color: var(--muted);">
                ${(comp.reasons || []).map(r => `<div>• ${escapeHtml(r)}</div>`).join("")}
              </div>
            </div>
          `).join("")}
        </div>
      </div>
    `;
  }).join("");
}

async function loadUnusedData() {
  if (state.unusedData) return;
  try {
    const res = await fetch(UNUSED_REPORT_PATH);
    if (res.ok) {
      state.unusedData = await res.json();
    }
  } catch (e) {
    console.warn("Failed to load unused data", e);
  }
}

function renderUnusedView() {
  const listEl = document.getElementById("unusedList");
  const badge = document.getElementById("unusedCountBadge");
  if (!listEl || !badge) return;
  
  if (!state.unusedData || !state.unusedData.unused_classes) {
    listEl.innerHTML = '<div class="muted">暂无冗余检测数据</div>';
    badge.textContent = "0";
    return;
  }

  const items = state.unusedData.unused_classes;
  badge.textContent = String(items.length);
  
  listEl.innerHTML = items.map(item => `
    <div class="list-item">
      <div class="list-item__title">${escapeHtml(item.class)}</div>
      <div style="margin-top: 4px; font-size: 12px; color: var(--muted);">
        未发现被调用记录
      </div>
    </div>
  `).join("");
}

async function loadIterationDocs() {
  if (!els.iterationList || !els.iterationContent) return;
  try {
    const res = await fetch(`${API_BASE}/iteration/list`);
    if (!res.ok) throw new Error("API Error");
    state.iterationDocs = await res.json();
  } catch {
    state.iterationDocs = [];
  }
}

function renderIterationList() {
  if (!els.iterationList) return;
  const list = state.iterationDocs || [];
  if (!list.length) {
    els.iterationList.innerHTML = '<div class="muted" style="padding: 16px;">暂无优化文档</div>';
    return;
  }
  els.iterationList.innerHTML = list.map(item => `
    <div class="list-item" onclick="openIterationDoc('${encodeURIComponent(item.path)}')">
      <div class="list-item__title">${escapeHtml(item.title || item.path)}</div>
      <div class="list-item__meta">${escapeHtml(item.path)}</div>
    </div>
  `).join("");
}

window.openIterationDoc = async (path) => {
  const normalized = decodeURIComponent(String(path || ""));
  if (!normalized) return;
  state.activeIterationPath = normalized;
  if (els.iterationPath) els.iterationPath.textContent = normalized;
  if (els.iterationContent) els.iterationContent.textContent = "加载中...";
  try {
    const res = await fetch(`${API_BASE}/iteration/file?path=${encodeURIComponent(normalized)}`);
    if (!res.ok) throw new Error("API Error");
    const data = await res.json();
    if (els.iterationContent) els.iterationContent.textContent = data?.content || "";
  } catch {
    if (els.iterationContent) els.iterationContent.textContent = "无法加载文档";
  }
};

function renderIterationView() {
  renderIterationList();
  if (state.activeIterationPath) {
    openIterationDoc(state.activeIterationPath);
  } else if (state.iterationDocs?.length) {
    openIterationDoc(state.iterationDocs[0].path);
  }
}

// Trace
async function performTrace() {
  const query = (els.traceInput.value || "").trim();
  if (!query) return;
  
  els.traceResults.innerHTML = '<div class="muted">正在分析语义相关性...</div>';
  
  try {
    const res = await fetch(`${API_BASE}/trace?query=${encodeURIComponent(query)}`);
    const data = await res.json();
    
    if (data.error) {
       els.traceResults.innerHTML = `<div class="pill pill--warn">${escapeHtml(data.error)}</div>`;
       return;
    }
    
    if (!data.traces || !data.traces.length) {
       els.traceResults.innerHTML = '<div class="muted">未找到相关路径</div>';
       return;
    }
    
    const renderPaths = (paths, title) => {
        if (!paths || !paths.length) return `<div class="muted" style="font-size: 12px;">无${title}</div>`;
        return `
          <div style="font-size: 12px; font-weight: 500; margin-bottom: 4px;">${title}</div>
          ${paths.map(p => `<div style="font-family: var(--mono); font-size: 11px; margin-bottom: 2px; color: #555;">${escapeHtml(p)}</div>`).join("")}
        `;
    };
    
    els.traceResults.innerHTML = data.traces.map(t => `
      <div class="card" style="margin-bottom: 12px; border: 1px solid var(--border);">
        <div class="card__header" style="background: var(--bg); padding: 8px 12px;">
          <span style="font-family: var(--mono); font-size: 13px;">${escapeHtml(t.anchor)}</span>
          <span class="pill pill--ok">Score: ${t.score}</span>
        </div>
        <div class="card__body" style="padding: 8px 12px;">
           <div style="margin-bottom: 8px;">
             ${renderPaths(t.upstream, "上游调用 (Callers)")}
           </div>
           <div style="height: 1px; background: var(--border); margin: 8px 0;"></div>
           <div>
             ${renderPaths(t.downstream, "下游逻辑 (Callees)")}
           </div>
        </div>
      </div>
    `).join("");
    
  } catch (e) {
    els.traceResults.innerHTML = `<div class="pill pill--warn">Error: ${escapeHtml(e.message)}</div>`;
  }
}

async function renderGraphsViewNew() {
  if (els.statCfgCount) els.statCfgCount.textContent = "-";
  if (els.statDfgCount) els.statDfgCount.textContent = "-";
  if (els.statKgNodes) els.statKgNodes.textContent = "-";
  try {
    const [featureRes, callRes, cfgRes, dfgRes] = await Promise.allSettled([
      fetch(FEATURE_CATALOG_PATH),
      fetch(CALL_GRAPH_PATH),
      fetch(CFG_EDGES_PATH),
      fetch(DFG_EDGES_PATH),
    ]);
    const features = featureRes.status === "fulfilled" && featureRes.value.ok ? (await featureRes.value.json()).features || [] : [];
    const callEdges = callRes.status === "fulfilled" && callRes.value.ok ? (await callRes.value.json()).edges || [] : [];
    const cfgEdges = cfgRes.status === "fulfilled" && cfgRes.value.ok ? (await cfgRes.value.json()).edges || [] : [];
    const dfgEdges = dfgRes.status === "fulfilled" && dfgRes.value.ok ? (await dfgRes.value.json()).edges || [] : [];

    if (els.statCfgCount) els.statCfgCount.textContent = String(cfgEdges.length);
    if (els.statDfgCount) els.statDfgCount.textContent = String(dfgEdges.length);
    if (els.statKgNodes) els.statKgNodes.textContent = String(new Set(callEdges.flatMap(e => [e.caller, e.callee])).size);

    graphRuntime.callEdges = callEdges;
    graphRuntime.featureById = new Map(features.map(f => [f.id, f]));
    graphRuntime.allMethods = new Set();
    graphRuntime.adjacency = new Map();
    graphRuntime.reverseAdjacency = new Map();

    for (const e of callEdges) {
      const from = e.caller || "";
      const to = e.callee || "";
      if (!from || !to) continue;
      graphRuntime.allMethods.add(from);
      graphRuntime.allMethods.add(to);
      if (!graphRuntime.adjacency.has(from)) graphRuntime.adjacency.set(from, new Set());
      if (!graphRuntime.reverseAdjacency.has(to)) graphRuntime.reverseAdjacency.set(to, new Set());
      graphRuntime.adjacency.get(from).add(to);
      graphRuntime.reverseAdjacency.get(to).add(from);
    }

    if (els.graphFeatureSelect) {
      const options = features.map(f => `<option value="${escapeHtml(f.id)}">${escapeHtml(f.name || f.id)}</option>`).join("");
      els.graphFeatureSelect.innerHTML = `<option value="">选择功能需求...</option>${options}`;
      if (features.length > 0 && !els.graphFeatureSelect.value) {
        els.graphFeatureSelect.value = features[0].id;
      }
    }

    if (els.dfgList) {
      const sample = dfgEdges.slice(0, 30);
      els.dfgList.innerHTML = sample.map(e => {
        const left = shortMethodName(e.src || "");
        const right = shortMethodName(e.dst || "");
        return `<div class="list-item" style="font-family: var(--mono); font-size: 11px; padding: 6px;">
          <span class="pill pill--info" style="margin-right: 4px;">${escapeHtml(e.label || "var")}</span>
          <span>${escapeHtml(left)}</span> <span style="color:#999">⇢</span> <span>${escapeHtml(right)}</span>
        </div>`;
      }).join("");
    }

    const redraw = () => drawFeatureFocusedGraph();
    if (els.graphApplyBtn) els.graphApplyBtn.onclick = redraw;
    if (els.graphFeatureSelect) els.graphFeatureSelect.onchange = redraw;
    if (els.graphDepthSelect) els.graphDepthSelect.onchange = redraw;
    if (els.graphLayoutSelect) els.graphLayoutSelect.onchange = () => applyCurrentLayout();
    if (els.resetZoomBtn) els.resetZoomBtn.onclick = () => { if (cyInstance) cyInstance.fit(); };

    drawFeatureFocusedGraph();
  } catch (e) {
    const container = document.getElementById("cy");
    if (container) container.innerHTML = `<div class="muted" style="padding:20px;">渲染失败: ${escapeHtml(e.message)}</div>`;
  }
}

function stripHash(methodName) {
  return String(methodName || "").replace(/#[a-f0-9]{6,}$/i, "");
}

function shortMethodName(methodName) {
  const x = stripHash(methodName);
  const parts = x.split(".");
  if (parts.length < 2) return x;
  return `${parts[parts.length - 2]}.${parts[parts.length - 1]}`;
}

function nodeKind(methodName) {
  const m = String(methodName || "");
  if (m.includes(".UI.") || /Activity|Fragment|ViewModel/i.test(m)) return "ui";
  if (m.includes(".service.") || /Api|Service|Client|Repository/i.test(m)) return "service";
  if (m.includes(".model.") || /Entity|Model|DTO/i.test(m)) return "model";
  if (/db|dao|sqlite|room/i.test(m)) return "data";
  return "core";
}

function findSeedMethods(feature) {
  const anchors = (feature?.anchors || []).map(a => String(a || "").trim()).filter(Boolean);
  if (!anchors.length) return [];
  const seeds = new Set();
  const all = Array.from(graphRuntime.allMethods || []);
  for (const anchor of anchors) {
    if (graphRuntime.allMethods.has(anchor)) {
      seeds.add(anchor);
      continue;
    }
    const prefix = stripHash(anchor);
    for (const m of all) {
      if (stripHash(m) === prefix) seeds.add(m);
    }
  }
  return Array.from(seeds);
}

function buildFocusedSubgraph(seedMethods, depthLimit) {
  const nodes = new Set(seedMethods);
  const queue = seedMethods.map(m => ({ m, d: 0 }));
  while (queue.length) {
    const { m, d } = queue.shift();
    if (d >= depthLimit) continue;
    const outs = Array.from(graphRuntime.adjacency.get(m) || []);
    const ins = Array.from(graphRuntime.reverseAdjacency.get(m) || []);
    for (const n of [...outs, ...ins]) {
      if (!nodes.has(n) && nodes.size < 140) {
        nodes.add(n);
        queue.push({ m: n, d: d + 1 });
      }
    }
  }
  const edges = graphRuntime.callEdges.filter(e => nodes.has(e.caller) && nodes.has(e.callee));
  return { nodes: Array.from(nodes), edges };
}

function applyCurrentLayout() {
  if (!cyInstance) return;
  const layoutName = els.graphLayoutSelect?.value || "breadthfirst";
  const options = { name: layoutName, animate: true, fit: true, padding: 24, directed: true };
  cyInstance.layout(options).run();
}

function drawFeatureFocusedGraph() {
  const featureId = els.graphFeatureSelect?.value || "";
  const feature = graphRuntime.featureById.get(featureId);
  const seedMethods = findSeedMethods(feature);
  const depth = Math.max(1, Number(els.graphDepthSelect?.value || "2"));
  const { nodes, edges } = buildFocusedSubgraph(seedMethods, depth);
  const elements = [];
  for (const method of nodes) {
    elements.push({
      data: {
        id: method,
        label: shortMethodName(method),
        fullName: method,
        kind: nodeKind(method),
      }
    });
  }
  for (const e of edges) {
    elements.push({
      data: {
        id: `${e.caller}->${e.callee}`,
        source: e.caller,
        target: e.callee,
        confidence: e.confidence ?? 0.5,
      }
    });
  }
  if (cyInstance) cyInstance.destroy();
  const container = document.getElementById("cy");
  if (!container) return;
  cyInstance = cytoscape({
    container,
    elements,
    style: [
      { selector: "node", style: { label: "data(label)", "font-size": 11, "text-wrap": "wrap", "text-max-width": 120, "background-color": "#94a3b8", color: "#334155", width: 26, height: 26, "text-valign": "bottom", "text-margin-y": 4 } },
      { selector: 'node[kind="ui"]', style: { "background-color": "#2563eb", color: "#1e293b", width: 34, height: 34 } },
      { selector: 'node[kind="service"]', style: { "background-color": "#0ea5e9", width: 30, height: 30 } },
      { selector: 'node[kind="model"]', style: { "background-color": "#a78bfa" } },
      { selector: 'node[kind="data"]', style: { "background-color": "#f59e0b" } },
      { selector: "edge", style: { width: 1.2, "line-color": "#cbd5e1", "target-arrow-shape": "triangle", "target-arrow-color": "#cbd5e1", "curve-style": "bezier", opacity: 0.9 } },
      { selector: ":selected", style: { "background-color": "#16a34a", "line-color": "#16a34a", "target-arrow-color": "#16a34a" } },
    ],
    layout: { name: els.graphLayoutSelect?.value || "breadthfirst", animate: true, directed: true, padding: 24 },
  });
  cyInstance.on("tap", "node", evt => showNodeDetails(evt.target.data()));
  cyInstance.fit();
  if (!nodes.length) {
    container.innerHTML = `<div class="muted" style="padding:20px;">未找到该功能的可视化链路，请调整深度或检查锚点。</div>`;
  }
}

function showNodeDetails(data) {
  const container = document.getElementById("graphDetails");
  if (!container) return;
  const featureId = els.graphFeatureSelect?.value || "";
  const feature = graphRuntime.featureById.get(featureId);
  const callers = Array.from(graphRuntime.reverseAdjacency.get(data.fullName) || []).slice(0, 8);
  const callees = Array.from(graphRuntime.adjacency.get(data.fullName) || []).slice(0, 8);
  container.innerHTML = `
    <div style="margin-bottom: 12px;">
      <div style="font-size: 12px; color: #64748b;">${escapeHtml(String(data.kind || "").toUpperCase())}</div>
      <h3 style="margin: 4px 0 8px 0; color:#0f172a;">${escapeHtml(data.label)}</h3>
      <div style="font-family: var(--mono); font-size: 12px; color:#334155; word-break: break-all;">${escapeHtml(stripHash(data.fullName))}</div>
    </div>
    <div style="border-top:1px solid #e2e8f0; padding-top:10px; margin-top:8px;">
      <div style="font-size:12px; color:#64748b; margin-bottom:6px;">功能需求</div>
      <div style="font-size:13px; color:#0f172a;">${escapeHtml(feature?.name || "未选择")}</div>
    </div>
    <div style="border-top:1px solid #e2e8f0; padding-top:10px; margin-top:10px;">
      <div style="font-size:12px; color:#64748b; margin-bottom:6px;">上游调用</div>
      ${(callers.length ? callers : ["无"]).map(m => `<div style="font-family:var(--mono); font-size:12px; color:#334155;">${escapeHtml(shortMethodName(m))}</div>`).join("")}
    </div>
    <div style="border-top:1px solid #e2e8f0; padding-top:10px; margin-top:10px;">
      <div style="font-size:12px; color:#64748b; margin-bottom:6px;">下游调用</div>
      ${(callees.length ? callees : ["无"]).map(m => `<div style="font-family:var(--mono); font-size:12px; color:#334155;">${escapeHtml(shortMethodName(m))}</div>`).join("")}
    </div>
    <div style="margin-top: 16px; border-top: 1px solid #eee; padding-top: 12px;">
      <h4 style="margin-bottom: 8px;">最近数据流 (DFG)</h4>
      <div id="dfgList" class="list" style="max-height: 200px; overflow-y: auto;">${document.getElementById("dfgList")?.innerHTML || ""}</div>
    </div>
  `;
}

// Router
function renderForRoute() {
  const { page } = parseHashRoute();
  setActiveNav(page);

  document.querySelectorAll(".view-section").forEach(el => el.classList.remove("view-section--active"));

  if (page === "home") {
    stopHistoryPolling();
    const view = document.getElementById("view-home");
    if (view) view.classList.add("view-section--active");
    loadRagProjects().then(() => {
      renderProjectList();
      return loadConversationMemory(state.activeRecordId);
    });
    return;
  }

  if (page === "history") {
    const view = document.getElementById("view-history");
    if (view) view.classList.add("view-section--active");
    loadHistory().then((records) => {
      const hasRunning = Array.isArray(records) && records.some(r => ["pending", "analyzing"].includes(String(r.status || "")));
      if (hasRunning) {
        scheduleHistoryPolling(3000);
      } else {
        stopHistoryPolling();
      }
    });
    return;
  }

  stopHistoryPolling();

  if (page === "risk") {
    const view = document.getElementById("view-risk");
    if (view) view.classList.add("view-section--active");
    loadRiskData().then(renderRiskView);
    return;
  }

  if (page === "unused") {
    const view = document.getElementById("view-unused");
    if (view) view.classList.add("view-section--active");
    loadUnusedData().then(renderUnusedView);
    return;
  }

  if (page === "trace") {
    const view = document.getElementById("view-trace");
    if (view) view.classList.add("view-section--active");
    return;
  }

  if (page === "iteration") {
    const view = document.getElementById("view-iteration");
    if (view) view.classList.add("view-section--active");
    loadIterationDocs().then(renderIterationView);
    return;
  }

  if (page === "graphs") {
    const view = document.getElementById("view-graphs");
    if (view) view.classList.add("view-section--active");
    renderGraphsViewNew();
    return;
  }

  if (page === "demo" || page === "report") {
    const view = document.getElementById("view-detail");
    if (view) view.classList.add("view-section--active");
    
    if (!state.catalog) {
      loadData().then(() => {
        applyFilters();
        renderList();
        ensureDefaultSelection();
      });
    } else {
      applyFilters();
      renderList();
      ensureDefaultSelection();
    }
    return;
  }
}

function formatStatus(status) {
  const value = String(status || "pending");
  if (value === "completed") return { cls: "status-badge status-badge--completed", text: "已完成" };
  if (value === "analyzing") return { cls: "status-badge status-badge--analyzing", text: "分析中" };
  if (value === "failed") return { cls: "status-badge status-badge--failed", text: "失败" };
  return { cls: "status-badge", text: "待处理" };
}

async function loadHistory() {
  if (!els.historyList) return;
  els.historyList.innerHTML = '<div class="muted" style="padding: 16px;">加载中...</div>';
  try {
    const res = await fetch(`${API_BASE}/history`);
    if (!res.ok) throw new Error("无法获取历史记录");
    const records = await res.json();
    if (!records.length) {
      els.historyList.innerHTML = '<div class="muted" style="padding: 16px;">暂无任务历史</div>';
      return [];
    }
    els.historyList.innerHTML = records.map(record => {
      const status = formatStatus(record.status);
      let primaryAction = `
        <button class="btn" onclick="startAnalyze('${escapeHtml(record.id || "")}')">开始分析</button>
      `;
      let extraActions = `
        <button class="btn btn--secondary" onclick="switchToChatProject('${escapeHtml(record.id || "")}')">设为对话项目</button>
      `;
      const deleteAction = `
        <button class="btn btn--danger" onclick="deleteHistoryRecord('${escapeHtml(record.id || "")}')">删除</button>
      `;

      if (record.status === "analyzing") {
        primaryAction = `
          <button class="btn" disabled>分析中...</button>
        `;
      } else if (record.status === "completed") {
        primaryAction = `
          <button class="btn" onclick="routeToRecordView('${escapeHtml(record.id || "")}', 'report')">功能详情</button>
        `;
        extraActions = `
          <button class="btn btn--secondary" onclick="routeToRecordView('${escapeHtml(record.id || "")}', 'graphs')">图谱分析</button>
          <button class="btn btn--secondary" onclick="routeToRecordView('${escapeHtml(record.id || "")}', 'risk')">风险分析</button>
          <button class="btn btn--secondary" onclick="routeToRecordView('${escapeHtml(record.id || "")}', 'trace')">智能追踪</button>
          <button class="btn btn--secondary" onclick="routeToRecordView('${escapeHtml(record.id || "")}', 'home')">AI 对话</button>
        `;
      }

      return `
        <div class="list-item">
          <div class="list-item__title">${escapeHtml(record.filename || record.id)}</div>
          <div class="list-item__meta" style="margin-bottom: 10px;">
            <span class="pill">${escapeHtml(record.upload_time || "")}</span>
            <span class="pill">ID: ${escapeHtml(record.id || "")}</span>
          </div>
          <div style="display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;">
            <span class="${status.cls}"><span class="status-dot ${record.status === "analyzing" ? "pulse" : ""}"></span>${status.text}</span>
            <div style="display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end;">
              ${primaryAction}
              ${extraActions}
              ${deleteAction}
            </div>
          </div>
        </div>
      `;
    }).join("");
    return records;
  } catch (e) {
    els.historyList.innerHTML = `<div class="muted" style="padding: 16px;">加载失败: ${escapeHtml(e.message)}</div>`;
    return [];
  }
}

async function loadRagProjects() {
  try {
    const res = await fetch(`${API_BASE}/rag/projects`);
    if (!res.ok) throw new Error("项目列表加载失败");
    state.ragProjects = await res.json();
    const hasActive = state.ragProjects.some(p => p.id === state.activeRecordId);
    if (!hasActive) {
      setActiveRecordId(state.ragProjects[0]?.id || "");
    }
  } catch (e) {
    console.warn("Failed to load rag projects", e);
    state.ragProjects = [];
  }
}

async function loadConversationMemory(recordId) {
  const rid = String(recordId || "").trim();
  if (!rid) {
    state.chatMessages = [];
    renderChat();
    return;
  }

  try {
    const params = new URLSearchParams({
      session_id: state.chatSessionId || DEFAULT_CHAT_SESSION_ID,
      limit: "30",
    });
    const res = await fetch(`${API_BASE}/rag/conversation/${encodeURIComponent(rid)}?${params.toString()}`);
    if (!res.ok) throw new Error("会话记忆加载失败");
    const data = await res.json();
    state.chatMessages = Array.isArray(data.history)
      ? data.history.map(item => ({ role: item.role || "assistant", content: item.content || "" }))
      : [];
    renderChat();
  } catch (e) {
    console.warn("Failed to load conversation memory", e);
    state.chatMessages = [];
    renderChat();
  }
}

function renderProjectList() {
  if (!els.ragProjectList) return;
  if (!state.ragProjects.length) {
    els.ragProjectList.innerHTML = '<div class="muted" style="padding: 16px;">暂无已完成分析项目，请先在“历史任务”中上传并分析。</div>';
    if (els.ragProjectHint) els.ragProjectHint.textContent = "请先完成一次项目分析";
    if (els.ragActiveProject) els.ragActiveProject.textContent = "未选择项目";
    return;
  }

  els.ragProjectList.innerHTML = state.ragProjects.map(project => {
    const isActive = project.id === state.activeRecordId;
    const activeCls = isActive ? "chat-project-item--active" : "";
    return `
      <div
        class="chat-project-item ${activeCls}"
        role="button"
        tabindex="0"
        aria-selected="${isActive ? "true" : "false"}"
        onclick="selectRagProject('${escapeHtml(project.id)}')"
      >
        ${isActive ? '<span class="chat-project-item__active-tag">当前</span>' : ""}
        <div class="chat-project-item__title">${escapeHtml(project.name || project.id)}</div>
        <div class="chat-project-item__meta">
          <span class="chat-project-item__time">${escapeHtml(project.upload_time || "")}</span>
          <span class="pill">${escapeHtml(project.status || "completed")}</span>
        </div>
      </div>
    `;
  }).join("");

  const activeProject = state.ragProjects.find(p => p.id === state.activeRecordId);
  if (els.ragProjectHint) {
    els.ragProjectHint.textContent = activeProject
      ? `当前项目: ${activeProject.name}`
      : "选择项目后再发起对话";
  }
  if (els.ragActiveProject) {
    els.ragActiveProject.textContent = activeProject
      ? `${activeProject.name}`
      : "未选择项目";
  }

  if (activeProject) {
    const selectedEl = els.ragProjectList.querySelector('.chat-project-item[aria-selected="true"]');
    if (selectedEl && typeof selectedEl.scrollIntoView === "function") {
      selectedEl.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }
}

function renderChat() {
  if (!els.chatMessages) return;
  const msgs = state.chatMessages;
  if (!msgs.length) {
    els.chatMessages.innerHTML = '<div class="chat-empty">请选择左侧项目，然后输入问题。系统会结合源码和意图分析结果进行检索。</div>';
  } else {
    els.chatMessages.innerHTML = msgs.map(item => {
      const roleCls = item.role === "user" ? "chat-message--user" : "chat-message--assistant";
      return `<div class="chat-message ${roleCls}">${escapeHtml(item.content || "")}</div>`;
    }).join("");
    els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
  }
  if (els.chatEvidence) els.chatEvidence.innerHTML = "";
}

function renderEvidence(contexts) {
  if (!els.chatEvidence) return;
  if (!contexts || !contexts.length) {
    els.chatEvidence.innerHTML = '<div class="muted" style="padding: 10px 12px;">本轮未命中关联文件</div>';
    return;
  }

  const extractFile = (ctx) => {
    const raw = String(ctx?.text || "");
    const fromMeta = (raw.match(/(?:^|\n)文件:([^\n]+)/) || [])[1] || "";
    const source = String(fromMeta || ctx?.path || "").trim();
    if (!source) return "";
    const clean = source.replace(/\\/g, "/");
    const parts = clean.split("/").filter(Boolean);
    return parts.length ? parts[parts.length - 1] : clean;
  };

  const files = [];
  const seen = new Set();
  for (const ctx of contexts) {
    const file = extractFile(ctx);
    if (!file || seen.has(file)) continue;
    seen.add(file);
    files.push(file);
    if (files.length >= 10) break;
  }

  if (!files.length) {
    els.chatEvidence.innerHTML = '<div class="muted" style="padding: 10px 12px;">本轮未命中关联文件</div>';
    return;
  }

  els.chatEvidence.innerHTML = `
    <div class="chat-file-hints__title">关联代码文件</div>
    <div class="chat-file-hints">
      ${files.map(name => `<span class="chat-file-chip">${escapeHtml(name)}</span>`).join("")}
    </div>
  `;
}

async function sendChatMessage() {
  const text = String(els.chatInput?.value || "").trim();
  if (!text || state.ragBusy) return;
  if (!state.activeRecordId) {
    if (els.chatEvidence) {
      els.chatEvidence.innerHTML = '<div class="muted" style="padding: 10px 12px;">请先在左侧选择一个已检测项目。</div>';
    }
    return;
  }

  state.chatMessages.push({ role: "user", content: text });
  renderChat();
  if (els.chatInput) els.chatInput.value = "";

  state.ragBusy = true;
  if (els.chatSendBtn) {
    els.chatSendBtn.disabled = true;
    els.chatSendBtn.textContent = "检索中...";
  }

  try {
    const res = await fetch(`${API_BASE}/rag/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        record_id: state.activeRecordId,
        message: text,
        session_id: state.chatSessionId || DEFAULT_CHAT_SESSION_ID,
        top_k: 6,
      }),
    });
    if (!res.ok) throw new Error("对话接口调用失败");
    const data = await res.json();
    state.chatMessages.push({ role: "assistant", content: data.answer || "未返回回答" });
    renderChat();
    renderEvidence(data.contexts || []);
  } catch (e) {
    state.chatMessages.push({ role: "assistant", content: `请求失败: ${e.message}` });
    renderChat();
  } finally {
    state.ragBusy = false;
    if (els.chatSendBtn) {
      els.chatSendBtn.disabled = false;
      els.chatSendBtn.textContent = "发送";
    }
  }
}

window.selectRagProject = (id) => {
  setActiveRecordId(id);
  renderProjectList();
  loadConversationMemory(state.activeRecordId);
};

window.resetConversationMemory = async () => {
  if (!state.activeRecordId) return;
  const confirmed = window.confirm("确认开始新会话吗？当前项目的对话记忆会被清空。");
  if (!confirmed) return;

  try {
    const params = new URLSearchParams({
      session_id: state.chatSessionId || DEFAULT_CHAT_SESSION_ID,
    });
    const res = await fetch(`${API_BASE}/rag/conversation/${encodeURIComponent(state.activeRecordId)}?${params.toString()}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error("清空会话失败");
    state.chatMessages = [];
    renderChat();
    if (els.chatEvidence) {
      els.chatEvidence.innerHTML = '<div class="muted" style="padding: 10px 12px;">已开始新会话，上下文记忆已清空。</div>';
    }
  } catch (e) {
    alert(`清空失败: ${e.message}`);
  }
};

window.switchToChatProject = (id) => {
  setActiveRecordId(id);
  location.hash = "#/home";
};

window.viewAnalysisResult = (id) => {
  setActiveRecordId(id);
  location.hash = "#/graphs";
};

window.routeToRecordView = (id, page) => {
  setActiveRecordId(id);
  location.hash = `#/${page || "home"}`;
};

window.startAnalyze = async (id) => {
  if (!id) return;
  try {
    const res = await fetch(`${API_BASE}/analyze/${encodeURIComponent(id)}`, { method: "POST" });
    if (!res.ok) throw new Error("启动分析失败");
    const records = await loadHistory();
    const hasRunning = Array.isArray(records) && records.some(r => ["pending", "analyzing"].includes(String(r.status || "")));
    if (hasRunning) scheduleHistoryPolling(2000);
  } catch (e) {
    alert(`启动失败: ${e.message}`);
  }
};

window.deleteHistoryRecord = async (id) => {
  if (!id) return;
  const confirmed = window.confirm("确认删除该历史任务吗？删除后无法恢复。");
  if (!confirmed) return;

  try {
    const res = await fetch(`${API_BASE}/history/${encodeURIComponent(id)}`, { method: "DELETE" });
    if (!res.ok) {
      let detail = "删除失败";
      try {
        const body = await res.json();
        detail = body.detail || detail;
      } catch {
        // Keep default detail.
      }
      throw new Error(detail);
    }

    if (state.activeRecordId === id) {
      setActiveRecordId("");
      state.chatMessages = [];
      renderChat();
    }

    await loadHistory();
    await loadRagProjects();
    renderProjectList();
  } catch (e) {
    alert(`删除失败: ${e.message}`);
  }
};

function initSettings() {
  // Keep placeholder to avoid breaking existing settings entry.
}

function initUpload() {
  if (!els.uploadZone || !els.fileInput) return;

  const triggerFile = () => els.fileInput && els.fileInput.click();
  els.uploadZone.addEventListener("click", triggerFile);

  els.uploadZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    els.uploadZone.classList.add("upload-zone--drag");
  });

  els.uploadZone.addEventListener("dragleave", () => {
    els.uploadZone.classList.remove("upload-zone--drag");
  });

  els.uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    els.uploadZone.classList.remove("upload-zone--drag");
    const file = e.dataTransfer?.files?.[0];
    if (file) {
      els.fileInput.files = e.dataTransfer.files;
      uploadAndAnalyze(file);
    }
  });

  els.fileInput.addEventListener("change", () => {
    const file = els.fileInput.files?.[0];
    if (file) uploadAndAnalyze(file);
  });
}

async function uploadAndAnalyze(file) {
  if (!file || !file.name.endsWith(".zip")) {
    alert("请上传 zip 文件");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  try {
    const uploadRes = await fetch(`${API_BASE}/upload`, {
      method: "POST",
      body: formData,
    });
    if (!uploadRes.ok) throw new Error("上传失败");
    const record = await uploadRes.json();

    const analyzeRes = await fetch(`${API_BASE}/analyze/${encodeURIComponent(record.id)}`, {
      method: "POST",
    });
    if (!analyzeRes.ok) throw new Error("分析启动失败");

    await loadHistory();
    scheduleHistoryPolling(2000);
    alert("上传成功，已开始分析。可在历史任务查看状态。");
  } catch (e) {
    alert(`操作失败: ${e.message}`);
  }
}

// Bootstrap
async function bootstrap() {
  console.log("TraceSystem frontend starting...");
  
  if (els.pickRootBtn) els.pickRootBtn.addEventListener("click", () => pickRootDirectory());

  if (els.traceBtn) els.traceBtn.addEventListener("click", performTrace);
  if (els.traceInput) els.traceInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") performTrace();
  });

  if (els.chatSendBtn) els.chatSendBtn.addEventListener("click", sendChatMessage);
  if (els.chatResetBtn) els.chatResetBtn.addEventListener("click", window.resetConversationMemory);
  if (els.chatInput) {
    els.chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") sendChatMessage();
    });
  }

  wireFilters();
  initSettings();
  initUpload();
  window.addEventListener("hashchange", renderForRoute);

  try {
    if (!location.hash) location.hash = "#/home";
    renderForRoute();
  } catch (e) {
    console.warn("Init error", e);
  }
}

bootstrap();
