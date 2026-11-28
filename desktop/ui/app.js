"use strict";

const byId = id => document.getElementById(id);
const fonts = byId("fonts");
const selectAll = byId("select-all");
const install = byId("install");
const replace = byId("replace");
const statusLine = byId("status");
const sources = byId("sources");
const refresh = byId("refresh");
const urlForm = byId("url-form");
const urlStatus = byId("url-status");
const showUrl = byId("show-url");
const sourceUrl = byId("source-url");
// Pickers, downloads, and batch installs can outlast JadeView's default five-minute timer.
const longOperation = {timeout: 2_147_483_647};
let scanId;
let pendingRefresh;
let refreshFeedbackTimer;

async function invoke(command, payload = {}, options) {
  const reply = await window.jade.invoke(command, payload, options);
  if (reply.error) throw new Error(reply.error);
  return reply.data;
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function selectedIndexes() {
  return Array.from(fonts.querySelectorAll("input:checked"), input => Number(input.value));
}

function updateSelection() {
  const available = fonts.querySelectorAll("input:not([disabled])").length;
  const count = selectedIndexes().length;
  selectAll.disabled = available === 0;
  selectAll.checked = count > 0 && count === available;
  selectAll.indeterminate = count > 0 && count < available;
  install.disabled = count === 0;
  install.textContent = count ? "Install selected (" + count + ")" : "Install selected";
}

function fontRow(font, index) {
  const row = document.createElement("tr");
  const input = document.createElement("input");
  input.type = "checkbox";
  input.id = "font-" + index;
  input.value = index;
  input.disabled = Boolean(font.error);
  const check = row.insertCell();
  check.className = "check";
  check.append(input);

  const split = Math.max(font.path.lastIndexOf("/"), font.path.lastIndexOf("\\"));
  const filename = font.path.slice(split + 1);
  const label = element("label", filename);
  label.htmlFor = input.id;
  if (split >= 0) label.append(element("span", font.path.slice(0, split), "parent"));
  row.insertCell().append(label);

  const type = row.insertCell();
  type.textContent = filename.split(".").at(-1).toUpperCase();
  if (font.kind) type.title = font.kind;
  row.insertCell().textContent = font.name ?? "—";
  const result = row.insertCell();
  if (font.error) {
    result.append(element("span", "Unreadable", "result failed"), element("span", font.error, "detail"));
  } else {
    result.textContent = "—";
  }
  return row;
}

function setUrlForm(open) {
  urlForm.hidden = !open;
  showUrl.setAttribute("aria-expanded", String(open));
  if (open) {
    sourceUrl.focus({preventScroll: true});
  } else {
    urlForm.reset();
    urlStatus.textContent = "";
  }
}

function showScan(scan) {
  const rows = document.createDocumentFragment();
  scan.fonts.forEach((font, index) => rows.append(fontRow(font, index)));
  fonts.replaceChildren(rows);
  scanId = scan.scanId;
  byId("source").textContent = scan.source;
  byId("source").hidden = false;
  const empty = scan.fonts.length === 0;
  const unreadable = scan.fonts.filter(font => font.error).length;
  const available = scan.fonts.length - unreadable;
  byId("scan-table").hidden = empty;
  byId("controls").hidden = available === 0;
  byId("scan-empty").hidden = !empty;
  byId("scan-empty").textContent = "No TTF, OTF, TTC or OTC files found.";
  setUrlForm(false);
  replace.checked = false;
  updateSelection();
  statusLine.textContent = available + (available === 1 ? " selectable font." : " selectable fonts.")
    + (unreadable ? " " + unreadable + " unreadable." : "");
}

function pickLocal(command) {
  return run(async () => {
    if (!await invoke(command, {}, longOperation)) return;
    const progress = byId("scan-progress");
    const timer = setTimeout(() => { progress.textContent = "Scanning fonts…"; }, 200);
    try {
      showScan(await invoke("scan_picked", {}, longOperation));
    } finally {
      clearTimeout(timer);
      progress.textContent = "";
    }
  }, {nativePicker: true});
}

function renderInstalledRows(installed) {
  const body = byId("installed");
  if (body.rows.length === installed.length && installed.every((font, index) => {
    const cells = body.rows[index].cells;
    return cells[0].textContent === font.name && cells[1].textContent === font.filename;
  })) return;

  const rows = document.createDocumentFragment();
  for (const font of installed) {
    const row = document.createElement("tr");
    row.insertCell().textContent = font.name;
    row.insertCell().textContent = font.filename;
    rows.append(row);
  }
  body.replaceChildren(rows);
}

async function updateInstalledList() {
  const empty = byId("installed-empty");
  const table = byId("installed-table");
  const count = byId("installed-count");
  try {
    const {installed} = await invoke("list");
    renderInstalledRows(installed);
    count.textContent = "(" + installed.length + ")";
    count.style.visibility = "";
    table.hidden = installed.length === 0;
    empty.hidden = !table.hidden;
    empty.textContent = "No fonts installed for this user.";
    return true;
  } catch (error) {
    // Keep the last count's space so a wrapped heading does not move the Retry button.
    count.style.visibility = "hidden";
    table.hidden = true;
    empty.hidden = false;
    empty.textContent = "Could not read installed fonts. " + (error.message ?? error);
    return false;
  }
}

function setRefreshFeedback(state) {
  if (refresh.dataset.feedback === state) return;
  refresh.dataset.feedback = state;
  refresh.textContent = {idle: "Refresh", loading: "Refreshing…", done: "✓ Refreshed", error: "Retry"}[state];
}

function refreshInstalled(manual = false) {
  if (pendingRefresh) {
    if (manual && refresh.dataset.feedback === "idle") setRefreshFeedback("loading");
    return pendingRefresh;
  }

  clearTimeout(refreshFeedbackTimer);
  if (manual && refresh.dataset.feedback === "done") {
    // Keep the previous confirmation visible if this repeat read finishes quickly.
    refreshFeedbackTimer = setTimeout(() => setRefreshFeedback("loading"), 180);
  } else {
    setRefreshFeedback(manual ? "loading" : "idle");
  }
  refresh.setAttribute("aria-busy", "true");
  pendingRefresh = updateInstalledList().then(ok => {
    clearTimeout(refreshFeedbackTimer);
    if (refresh.dataset.feedback !== "idle") {
      setRefreshFeedback(ok ? "done" : "error");
      if (ok) refreshFeedbackTimer = setTimeout(() => setRefreshFeedback("idle"), 2000);
    }
  }).finally(() => {
    refresh.removeAttribute("aria-busy");
    pendingRefresh = undefined;
  });
  return pendingRefresh;
}

function showBatch(selected, batch) {
  const results = new Map(batch.results.map(result => [result.index, result]));
  const labels = {installed: "Installed", skipped: "Skipped", failed: "Failed", unattempted: "Not attempted"};
  const counts = new Map();
  for (const index of selected) {
    const {status, message} = results.get(index) ?? {status: "unattempted"};
    const cell = fonts.rows[index].lastElementChild;
    cell.replaceChildren(element("span", labels[status], "result " + status));
    if (message) cell.append(element("span", message, "detail"));
    counts.set(status, (counts.get(status) ?? 0) + 1);
  }
  const summary = Array.from(counts)
    .map(([status, count]) => count + " " + labels[status].toLowerCase()).join(", ");
  statusLine.textContent = summary + "." + (batch.error ? " " + batch.error : "");
}

async function installSelected() {
  const selected = selectedIndexes();
  statusLine.textContent = "Installing selected fonts…";
  for (const row of fonts.rows) {
    if (!row.querySelector("input").disabled) row.lastElementChild.textContent = "—";
  }
  try {
    const batch = await invoke("install", {scanId, selected, replace: replace.checked}, longOperation);
    showBatch(selected, batch);
  } finally {
    replace.checked = false;
    // A read started before installation can still contain the old list.
    await pendingRefresh;
    await refreshInstalled();
  }
}

async function run(task, {feedback = statusLine, nativePicker = false} = {}) {
  if (sources.disabled || sources.inert) return;
  const selection = byId("selection");
  const focused = document.activeElement;
  // The native dialog is modal. Keep the background controls in place and in their normal colors.
  const lock = nativePicker ? "inert" : "disabled";
  sources[lock] = refresh[lock] = selection[lock] = true;
  try {
    await task();
  } catch (error) {
    feedback.textContent = String(error.message ?? error);
  } finally {
    sources[lock] = refresh[lock] = selection[lock] = false;
    if (document.activeElement === document.body) {
      const target = urlForm.hidden && urlForm.contains(focused) ? showUrl : focused;
      target.focus({preventScroll: true});
    }
  }
}

selectAll.addEventListener("change", () => {
  for (const input of fonts.querySelectorAll("input:not([disabled])")) input.checked = selectAll.checked;
  updateSelection();
});
fonts.addEventListener("change", updateSelection);
byId("choose").addEventListener("click", () => pickLocal("pick_folder"));
byId("choose-zip").addEventListener("click", () => pickLocal("pick_zip"));
showUrl.addEventListener("click", () => setUrlForm(urlForm.hidden));
urlForm.addEventListener("submit", event => {
  event.preventDefault();
  run(async () => {
    urlStatus.textContent = "Downloading and scanning fonts…";
    showScan(await invoke("open_url", {url: sourceUrl.value}, longOperation));
  }, {feedback: urlStatus});
});
function cancelUrl() {
  setUrlForm(false);
  showUrl.focus({preventScroll: true});
}
byId("cancel-url").addEventListener("click", cancelUrl);
sources.addEventListener("keydown", event => {
  if (event.key === "Escape" && !urlForm.hidden && !sources.disabled) {
    event.preventDefault();
    cancelUrl();
  }
});
function dismissOutside(event) {
  if (!urlForm.hidden && !sources.disabled && !urlForm.contains(event.target) && !showUrl.contains(event.target)) {
    setUrlForm(false);
  }
}
document.addEventListener("pointerdown", dismissOutside);
document.addEventListener("focusin", dismissOutside);
install.addEventListener("click", () => run(installSelected));
refresh.addEventListener("click", () => refreshInstalled(true));
window.addEventListener("load", () => refreshInstalled());
