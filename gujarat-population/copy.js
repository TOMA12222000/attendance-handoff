"use strict";
const files = {"mandal-facts": "mandal/factbook.md", facts: "factbook.md", "overlay-prompt": "copilot-overlay.txt"};
for (const button of document.querySelectorAll("[data-copy]")) {
  const key = button.dataset.copy;
  const body = document.getElementById(key);
  const status = document.getElementById(key + "-status");
  fetch(files[key]).then(response => {
    if (!response.ok) throw new Error("HTTP " + response.status);
    return response.text();
  }).then(value => {
    body.textContent = value;
    button.disabled = false;
  }).catch(() => {
    body.textContent = "読み込めませんでした。取得リンクからファイルを開いてください。";
  });
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(body.textContent);
      status.textContent = "コピーしました";
    } catch {
      status.textContent = "本文を選択してコピーしてください";
    }
  });
}
