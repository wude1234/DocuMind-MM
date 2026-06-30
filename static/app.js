const docSelect = document.querySelector("#doc");
const modeSelect = document.querySelector("#mode");
const topKInput = document.querySelector("#topK");
const questionInput = document.querySelector("#question");
const statusEl = document.querySelector("#status");
const answerEl = document.querySelector("#answer");
const evidenceEl = document.querySelector("#evidence");
const debugEl = document.querySelector("#debug");
const validationEl = document.querySelector("#validation");
const highlightEl = document.querySelector("#highlight");
const routedDocsEl = document.querySelector("#routedDocs");
const summaryEl = document.querySelector("#summary");
const evalPanelEl = document.querySelector("#evalPanel");

document.querySelector("#refresh").addEventListener("click", loadDocuments);
document.querySelector("#query").addEventListener("click", runQuery);
document.querySelector("#runEval").addEventListener("click", runEval);
docSelect.addEventListener("change", syncModeWithDocumentScope);
document.querySelectorAll("[data-q]").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.q;
    runQuery();
  });
});

loadDocuments();

async function loadDocuments() {
  statusEl.textContent = "加载文档";
  const response = await fetch("/documents");
  const data = await response.json();
  docSelect.innerHTML = "";
  const autoOption = document.createElement("option");
  autoOption.value = "__auto__";
  autoOption.textContent = "自动选择相关 PDF · 全库路由";
  docSelect.appendChild(autoOption);
  for (const doc of data.documents || []) {
    const option = document.createElement("option");
    option.value = doc.doc_id;
    option.textContent = `${doc.doc_id} · ${doc.page_count || "?"}p · ${doc.block_count || "?"} blocks`;
    docSelect.appendChild(option);
  }
  docSelect.value = "__auto__";
  syncModeWithDocumentScope();
  statusEl.textContent = (data.documents || []).length ? "就绪 · 默认全库自动路由" : "没有文档，请先上传";
}

async function runQuery() {
  if (!docSelect.value) {
    statusEl.textContent = "没有可查询文档";
    return;
  }
  statusEl.textContent = "查询中";
  answerEl.textContent = "";
  evidenceEl.innerHTML = "";
  debugEl.textContent = "";
  validationEl.textContent = "";
  routedDocsEl.textContent = "";
  summaryEl.innerHTML = "";
  highlightEl.style.display = "none";

  const payload = {
    question: questionInput.value,
    top_k: Number(topKInput.value || 5),
    mode: modeSelect.value,
  };
  if (docSelect.value !== "__auto__") {
    payload.doc_id = docSelect.value;
    if (payload.mode === "multi-hybrid") {
      payload.doc_ids = [docSelect.value];
    }
  }

  const startedAt = performance.now();
  const response = await fetch("/query", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  const elapsed = ((performance.now() - startedAt) / 1000).toFixed(2);
  if (!response.ok) {
    statusEl.textContent = "失败";
    answerEl.textContent = data.detail || JSON.stringify(data);
    return;
  }

  statusEl.textContent = `完成 · ${elapsed}s`;
  answerEl.textContent = data.answer || "";
  renderRoutedDocs(data);
  renderSummaries(data.doc_ids || (data.doc_id ? [data.doc_id] : []));
  renderValidation(data.retrieval_debug?.answer_validation);
  renderEvidence(data.evidence || []);
  renderHighlight(data.highlighted_image_path);
  debugEl.textContent = JSON.stringify(data.retrieval_debug || {}, null, 2);
}

function syncModeWithDocumentScope() {
  if (docSelect.value === "__auto__") {
    modeSelect.value = "multi-hybrid";
  }
}

function renderRoutedDocs(data) {
  const router = data.retrieval_debug?.hybrid?.router;
  const routed = router?.routed_doc_ids || data.doc_ids || [];
  if (!routed.length) {
    routedDocsEl.textContent = "";
    return;
  }
  const candidates = router?.candidates || [];
  const scores = new Map(candidates.map((item) => [item.doc_id, item.score]));
  routedDocsEl.innerHTML = routed.map((docId) => {
    const score = scores.has(docId) ? ` · score=${Number(scores.get(docId)).toFixed(4)}` : "";
    return `<span>${escapeHtml(docId)}${score}</span>`;
  }).join("");
}

function renderValidation(validation) {
  if (!validation) return;
  validationEl.textContent = JSON.stringify({
    numeric_check: validation.numeric_check,
    rewritten: validation.rewritten,
    reason: validation.reason,
    evidence_percentages: validation.evidence_percentages,
    answer_percentages: validation.answer_percentages,
    term_check: validation.term_check,
  }, null, 2);
}

function renderEvidence(items) {
  evidenceEl.innerHTML = "";
  for (const item of items) {
    const div = document.createElement("div");
    div.className = "evidence-item";
    const pdfLink = item.pdf_path
      ? `<a href="/static-file?path=${encodeURIComponent(item.pdf_path)}#page=${item.page_id}" target="_blank" rel="noreferrer">打开PDF</a>`
      : "";
    const imageLink = item.highlighted_image_path
      ? `<button class="mini" data-highlight="${escapeAttr(item.highlighted_image_path)}">显示高亮</button>`
      : "";
    div.innerHTML = `
      <div class="meta">doc=${item.doc_id || "-"} · page=${item.page_id} · block=${item.block_id || "-"} · score=${Number(item.score || 0).toFixed(4)}</div>
      <div class="actions">${imageLink}${pdfLink}</div>
      <div>${escapeHtml(item.evidence_text || "")}</div>
    `;
    const button = div.querySelector("[data-highlight]");
    if (button) {
      button.addEventListener("click", () => renderHighlight(button.dataset.highlight));
    }
    evidenceEl.appendChild(div);
  }
}

function renderHighlight(path) {
  if (!path) return;
  highlightEl.src = `/static-file?path=${encodeURIComponent(path)}`;
  highlightEl.style.display = "block";
}

async function renderSummaries(docIds) {
  const unique = [...new Set(docIds.filter(Boolean))].slice(0, 4);
  if (!unique.length) return;
  const cards = [];
  for (const docId of unique) {
    try {
      const response = await fetch(`/documents/${encodeURIComponent(docId)}/summary`);
      if (response.ok) cards.push(await response.json());
    } catch {
      // summary is optional in the UI
    }
  }
  summaryEl.innerHTML = cards.map(renderSummaryCard).join("");
}

async function runEval() {
  evalPanelEl.textContent = "评测中";
  const response = await fetch("/eval/run", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({}),
  });
  const data = await response.json();
  if (!response.ok) {
    evalPanelEl.textContent = data.detail || JSON.stringify(data);
    return;
  }
  evalPanelEl.innerHTML = `
    <div class="eval-metrics">
      <span>total=${data.total}</span>
      <span>doc_recall=${Number(data.doc_recall_rate || 0).toFixed(2)}</span>
      <span>term=${Number(data.answer_term_rate || 0).toFixed(2)}</span>
      <span>citation=${Number(data.citation_hit_rate || 0).toFixed(2)}</span>
      <span>latency=${Number(data.avg_latency_sec || 0).toFixed(2)}s</span>
    </div>
    ${(data.cases || []).map((item) => `
      <div class="eval-case">
        <div class="meta">${escapeHtml(item.question_id)} · docs=${escapeHtml((item.routed_doc_ids || []).join(","))}</div>
        <div>${escapeHtml(item.question)}</div>
      </div>
    `).join("")}
  `;
}

function renderSummaryCard(card) {
  const keywords = (card.keywords || []).slice(0, 8).map((item) => `<span>${escapeHtml(item)}</span>`).join("");
  const methods = (card.methods || []).slice(0, 2).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  return `
    <div class="summary-card">
      <div class="meta">doc=${escapeHtml(card.doc_id)}</div>
      <h3>${escapeHtml(card.title || "Untitled")}</h3>
      <p>${escapeHtml(card.abstract || "")}</p>
      <ul>${methods}</ul>
      <div class="keywords">${keywords}</div>
    </div>
  `;
}

function escapeHtml(value) {
  return String(value || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function escapeAttr(value) {
  return escapeHtml(value).replaceAll('"', "&quot;");
}
