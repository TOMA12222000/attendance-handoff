"use strict";

const status = document.querySelector("#copy-status");
const manual = document.querySelector("#manual-copy");
let statusTimeout;
function report(text) {
  status.textContent = text;
  clearTimeout(statusTimeout);
  statusTimeout = setTimeout(() => { status.textContent = ""; }, 4500);
}
async function copyContent(text) {
  try {
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(text);
      report("コピーしました");
      return;
    }
  } catch {
    // Clipboard permission can be limited on managed browsers.
  }
  const fallback = document.createElement("textarea");
  fallback.value = text;
  fallback.style.cssText = "position:fixed;left:0;top:0;opacity:0";
  document.body.append(fallback);
  fallback.select();
  let copied = false;
  try { copied = document.execCommand("copy"); } catch {}
  fallback.remove();
  if (copied) {
    report("コピーしました");
  } else {
    const field = manual.querySelector("textarea");
    field.value = text;
    manual.showModal();
    field.select();
  }
}
for (const button of document.querySelectorAll("[data-copy]")) {
  button.addEventListener("click", () => {
    const body = document.getElementById(button.dataset.copy);
    const value = body.tagName === "TABLE"
      ? Array.from(body.rows, row => Array.from(row.cells, cell => cell.textContent.trim()).join("\t")).join("\n")
      : body.value ?? body.textContent.trim();
    void copyContent(value);
  });
}

const viewer = document.querySelector("#viewer");
const title = document.querySelector("#viewer-title");
const preview = document.querySelector("#viewer-image");
const target = document.querySelector("#viewer-file");
let trigger;
for (const link of document.querySelectorAll("[data-zoom]")) {
  link.addEventListener("click", event => {
    if (!viewer.showModal || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    trigger = link;
    title.textContent = link.closest("figure").querySelector("img").alt;
    preview.src = link.href;
    preview.alt = title.textContent;
    preview.style.width = "100%";
    target.href = link.href;
    viewer.showModal();
  });
}
viewer.querySelector('[data-size="fit"]').addEventListener("click", () => { preview.style.width = "100%"; });
viewer.querySelector('[data-size="full"]').addEventListener("click", () => { preview.style.width = (preview.naturalWidth || 3456) + "px"; });
viewer.addEventListener("close", () => trigger?.focus());
