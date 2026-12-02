// Pitch page: fetch the PDF (remote repository first, local copy as fallback) and draw every slide.
// The PDF is opened as a blob, so "Open PDF" shows it in the browser instead of downloading it.
(function () {
  const box = document.getElementById("pitch-slides");
  const status = document.getElementById("pitch-status");
  if (!box || !window.pdfjsLib) { if (status) status.textContent = "Could not load the PDF viewer."; return; }
  pdfjsLib.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
  const sources = [box.dataset.remote, box.dataset.local].filter(Boolean);
  let blobUrl = null;

  async function fetchFirst() {
    for (const url of sources) {
      try {
        const sep = url.includes("?") ? "&" : "?";
        const r = await fetch(url.startsWith("http") ? url + sep + "t=" + Date.now() : url, { cache: "no-store" });
        if (r.ok) return { data: await r.arrayBuffer(), url };
      } catch (e) { /* try the next source */ }
    }
    throw new Error("no source reachable");
  }

  async function render() {
    const { data, url } = await fetchFirst();
    blobUrl = URL.createObjectURL(new Blob([data], { type: "application/pdf" }));
    const pdf = await pdfjsLib.getDocument({ data: new Uint8Array(data) }).promise;
    const remote = url === box.dataset.remote;
    status.textContent = pdf.numPages + " slides · " + (remote ? "latest version from the pitch repository"
                                                                 : "copy published with this site");
    const ratio = window.devicePixelRatio || 1;
    for (let n = 1; n <= pdf.numPages; n++) {
      const page = await pdf.getPage(n);
      const base = page.getViewport({ scale: 1 });
      const scale = (box.clientWidth / base.width) * ratio;
      const view = page.getViewport({ scale });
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
  render().catch(function () { status.textContent = "The PDF could not be loaded."; });
})();
