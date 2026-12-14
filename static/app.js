const form = document.getElementById("analyzeForm");
const input = document.getElementById("messageInput");
const analyzeButton = document.getElementById("analyzeButton");
const charCount = document.getElementById("charCount");
const emptyState = document.getElementById("emptyState");
const resultContent = document.getElementById("resultContent");
const notice = document.getElementById("notice");
const drawer = document.getElementById("historyDrawer");
const backdrop = document.getElementById("drawerBackdrop");
const historyList = document.getElementById("historyList");
const historyPrev = document.getElementById("historyPrev");
const historyNext = document.getElementById("historyNext");
const historyPageLabel = document.getElementById("historyPageLabel");
const toast = document.getElementById("toast");
const reformulateButton = document.getElementById("reformulateButton");
const reformulationResult = document.getElementById("reformulationResult");
const reformulationText = document.getElementById("reformulationText");

let currentAnalysisId = null;
let historyPage = 1;
let toastTimer;

input.addEventListener("input", () => {
  charCount.textContent = `${input.value.length} / 5000`;
});

function setNotice(message, success = false) {
  notice.textContent = message;
  notice.classList.toggle("success", success);
  notice.classList.remove("hidden");
}

function clearNotice() {
  notice.textContent = "";
  notice.classList.add("hidden");
  notice.classList.remove("success");
}

async function requestJson(url, options = {}) {
  let response;
  try {
    response = await fetch(url, { credentials: "same-origin", ...options });
  } catch {
    throw new Error("Не удалось связаться с сервером. Проверьте подключение и повторите попытку.");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.detail || "Запрос не выполнен. Попробуйте ещё раз.");
  }
  return body;
}

function setBusy(button, busy, busyText) {
  if (busy) {
    button.dataset.originalHtml = button.innerHTML;
    button.disabled = true;
    button.textContent = busyText;
  } else {
    button.disabled = false;
    if (button.dataset.originalHtml) button.innerHTML = button.dataset.originalHtml;
  }
}

function renderAnalysis(data) {
  currentAnalysisId = data.id;
  emptyState.classList.add("hidden");
  resultContent.classList.remove("hidden");
  const card = document.getElementById("emotionCard");
  card.style.setProperty("--emotion", data.emotion.color);
  document.getElementById("emotionLabel").textContent = data.emotion.label;
  document.getElementById("emotionRationale").textContent = data.rationale;
  document.getElementById("intensityValue").textContent = `${Math.round(data.intensity * 100)}%`;
  document.getElementById("confidenceValue").textContent = `${Math.round(data.confidence * 100)}%`;
  document.getElementById("assistantResponse").textContent = data.assistant_response;
  document.getElementById("emotionSymbol").textContent = data.emotion.code === "neutral" ? "•" : "✦";
  reformulationText.value = data.reformulation || "";
  reformulationResult.classList.toggle("hidden", !data.reformulation);
  document.getElementById("reformulateButton").disabled = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) {
    input.focus();
    setNotice("Введите текст сообщения перед отправкой.");
    return;
  }
  clearNotice();
  setBusy(analyzeButton, true, "Анализируем…");
  try {
    const data = await requestJson("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    renderAnalysis(data);
    await loadHistory(1);
  } catch (error) {
    setNotice(error.message);
  } finally {
    setBusy(analyzeButton, false);
  }
});

reformulateButton.addEventListener("click", async () => {
  if (!currentAnalysisId) return;
  clearNotice();
  setBusy(reformulateButton, true, "Подбираем…");
  try {
    const result = await requestJson(`/api/analyses/${currentAnalysisId}/reformulate`, {
      method: "POST",
    });
    reformulationText.value = result.text;
    reformulationResult.classList.remove("hidden");
    showToast("Формулировка готова");
    await loadHistory(historyPage);
  } catch (error) {
    setNotice(error.message);
  } finally {
    setBusy(reformulateButton, false);
  }
});

document.getElementById("copyButton").addEventListener("click", async () => {
  if (!reformulationText.value) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("Clipboard API unavailable");
    await navigator.clipboard.writeText(reformulationText.value);
    showToast("Текст скопирован");
  } catch {
    reformulationText.focus();
    reformulationText.select();
    showToast("Буфер недоступен — выделите и скопируйте текст вручную");
  }
});

function formatDate(value) {
  return new Intl.DateTimeFormat("ru-RU", {
    day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit",
  }).format(new Date(value));
}

async function loadHistory(page = 1) {
  historyPage = page;
  try {
    const data = await requestJson(`/api/history?page=${page}&page_size=20`);
    historyPageLabel.textContent = `${data.page}`;
    historyPrev.disabled = data.page <= 1;
    historyNext.disabled = data.page * data.page_size >= data.total;
    historyList.replaceChildren();
    if (!data.items.length) {
      const empty = document.createElement("p");
      empty.className = "history-empty";
      empty.textContent = data.total ? "На этой странице записей нет." : "Здесь появятся ваши анализы.";
      historyList.append(empty);
      return;
    }
    data.items.forEach((item) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "history-item";
      const meta = document.createElement("span");
      meta.className = "history-meta";
      const date = document.createElement("time");
      date.dateTime = item.created_at;
      date.textContent = formatDate(item.created_at);
      const emotion = document.createElement("span");
      emotion.className = "history-emotion";
      emotion.style.color = item.emotion.color;
      emotion.textContent = item.emotion.label;
      meta.append(date, emotion);
      const preview = document.createElement("span");
      preview.className = "history-preview";
      preview.textContent = item.preview;
      button.append(meta, preview);
      button.addEventListener("click", () => openHistoryItem(item.id));
      historyList.append(button);
    });
  } catch (error) {
    historyList.replaceChildren();
    const message = document.createElement("p");
    message.className = "history-empty";
    message.textContent = error.message;
    historyList.append(message);
    historyPrev.disabled = true;
    historyNext.disabled = true;
  }
}

async function openHistoryItem(id) {
  clearNotice();
  try {
    const item = await requestJson(`/api/history/${id}`);
    renderAnalysis(item);
    input.value = item.message;
    charCount.textContent = `${input.value.length} / 5000`;
    closeDrawer();
  } catch (error) {
    closeDrawer();
    setNotice(error.message);
    await loadHistory(historyPage);
  }
}

function openDrawer() {
  drawer.classList.add("open");
  drawer.setAttribute("aria-hidden", "false");
  backdrop.classList.remove("hidden");
  document.getElementById("historyOpen").setAttribute("aria-expanded", "true");
  document.getElementById("historyClose").focus();
  loadHistory(1);
}

function closeDrawer() {
  drawer.classList.remove("open");
  drawer.setAttribute("aria-hidden", "true");
  backdrop.classList.add("hidden");
  document.getElementById("historyOpen").setAttribute("aria-expanded", "false");
  document.getElementById("historyOpen").focus();
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("visible");
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove("visible"), 2600);
}

document.getElementById("historyOpen").addEventListener("click", openDrawer);
document.getElementById("historyClose").addEventListener("click", closeDrawer);
backdrop.addEventListener("click", closeDrawer);
historyPrev.addEventListener("click", () => loadHistory(Math.max(1, historyPage - 1)));
historyNext.addEventListener("click", () => loadHistory(historyPage + 1));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && drawer.classList.contains("open")) closeDrawer();
});

loadHistory(1);
