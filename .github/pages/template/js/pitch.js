// Pitch page: fetch the PDF from the pitch repository and draw every slide with PDF.js.
// The PDF is opened as a blob, so "Open PDF" shows it in the browser instead of downloading it.
(function () {
  const box = document.getElementById("pitch-slides");
  if (!box || !window.pdfjsLib) return;
  pdfjsLib.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
  let blobUrl = null;

  async function render() {
    const url = box.dataset.src;
    const r = await fetch(url + (url.includes("?") ? "&" : "?") + "t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const data = await r.arrayBuffer();
    blobUrl = URL.createObjectURL(new Blob([data], { type: "application/pdf" }));
    const pdf = await pdfjsLib.getDocument({ data: new Uint8Array(data) }).promise;
    const ratio = window.devicePixelRatio || 1;
    for (let n = 1; n <= pdf.numPages; n++) {
      const page = await pdf.getPage(n);
      const base = page.getViewport({ scale: 1 });
      const view = page.getViewport({ scale: (box.clientWidth / base.width) * ratio });
      const canvas = document.createElement("canvas");
      canvas.width = view.width; canvas.height = view.height;
      const fig = document.createElement("figure"); fig.className = "pitch-slide";
      const cap = document.createElement("figcaption"); cap.textContent = n + " / " + pdf.numPages;
      fig.appendChild(canvas); fig.appendChild(cap); box.appendChild(fig);
      await page.render({ canvasContext: canvas.getContext("2d"), viewport: view }).promise;
    }
  }

  document.querySelectorAll(".pitch-open").forEach(function (button) {
    button.addEventListener("click", function () {
      if (!blobUrl) return;
      if (button.dataset.target === "new") window.open(blobUrl, "_blank", "noopener");
      else window.location.href = blobUrl;
    });
  });
  render().catch(function () { /* no fallback: the page stays without slides */ });
})();
