const statusLine = document.querySelector("#status");
let statusTimer;

function showStatus(message) {
  statusLine.textContent = message;
  clearTimeout(statusTimer);
  statusTimer = setTimeout(() => { statusLine.textContent = ""; }, 6500);
}

for (const button of document.querySelectorAll("button[data-image]")) {
  button.addEventListener("click", async () => {
    const image = document.getElementById(button.dataset.image);
    try {
      if (!window.ClipboardItem || !navigator.clipboard?.write) {
        showStatus("画像を右クリックしてコピーするか、原寸PNGをダウンロードしてください。");
        return;
      }
      const png = fetch(image.src).then(response => {
        if (!response.ok) throw new Error("PNG download failed");
        return response.blob();
      });
      await navigator.clipboard.write([new ClipboardItem({ "image/png": png })]);
      showStatus("画像をコピーしました。");
    } catch {
      showStatus("画像を右クリックしてコピーするか、原寸PNGをダウンロードしてください。");
    }
  });
}

async function copyText(value, element, successMessage) {
  try {
    await navigator.clipboard.writeText(value);
    showStatus(successMessage);
  } catch {
    const range = document.createRange();
    const selection = window.getSelection();
    range.selectNodeContents(element);
    selection.removeAllRanges();
    selection.addRange(range);
    showStatus("選択範囲を Ctrl+C でコピーできます。");
  }
}

document.querySelector("#copy-message").addEventListener("click", () => {
  const message = document.querySelector("#message");
  return copyText(message.textContent.trim(), message, "メッセージをコピーしました。");
});

document.querySelector("#copy-waterway").addEventListener("click", () => {
  const table = document.querySelector("#waterway-table");
  const value = Array.from(table.rows, row =>
    Array.from(row.cells, cell => cell.textContent.trim()).join("\t")
  ).join("\n");
  return copyText(value, table, "表をコピーしました。");
});
