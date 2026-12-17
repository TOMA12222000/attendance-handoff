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

document.querySelector("#copy-message").addEventListener("click", async () => {
  const message = document.querySelector("#message");
  try {
    await navigator.clipboard.writeText(message.textContent.trim());
    showStatus("メッセージをコピーしました。");
  } catch {
    const range = document.createRange();
    const selection = window.getSelection();
    range.selectNodeContents(message);
    selection.removeAllRanges();
    selection.addRange(range);
    showStatus("選択した本文を Ctrl+C でコピーできます。");
  }
});
