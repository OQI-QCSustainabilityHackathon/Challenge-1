// Pitch page: show the slides as JPG images rendered in the pitch repository.
// slides.json lists them; images load lazily, and the PDF is downloaded only when "Open PDF" is clicked.
(function () {
  const box = document.getElementById("pitch-slides");
  if (!box) return;
  const pdfUrl = box.dataset.src;
  const base = box.dataset.slides;

  async function showSlides() {
    const r = await fetch(base + "slides.json");
    if (!r.ok) throw new Error("HTTP " + r.status);
    const names = (await r.json()).slides || [];
    names.forEach(function (name, i) {
      const fig = document.createElement("figure"); fig.className = "pitch-slide";
      const img = document.createElement("img");
      img.src = base + name; img.alt = "Pitch slide " + (i + 1) + " of " + names.length;
      img.decoding = "async"; if (i > 0) img.loading = "lazy";
      const cap = document.createElement("figcaption"); cap.textContent = (i + 1) + " / " + names.length;
      fig.appendChild(img); fig.appendChild(cap); box.appendChild(fig);
    });
  }

  // raw.githubusercontent.com serves the PDF as a download, so it is opened as a blob.
  // The tab is opened at click time (so it is not blocked) and filled when the PDF arrives.
  document.querySelectorAll(".pitch-open").forEach(function (button) {
    button.addEventListener("click", async function () {
      if (!pdfUrl) return;
      const tab = button.dataset.target === "new" ? window.open("", "_blank") : null;
      if (tab) tab.document.title = "Loading pitch…";
      try {
        const r = await fetch(pdfUrl);
        if (!r.ok) throw new Error("HTTP " + r.status);
        const blobUrl = URL.createObjectURL(new Blob([await r.arrayBuffer()], { type: "application/pdf" }));
        if (tab) tab.location.href = blobUrl; else window.location.href = blobUrl;
      } catch (e) {
        if (tab) tab.location.href = pdfUrl; else window.location.href = pdfUrl;
      }
    });
  });

  showSlides().catch(function () { /* no fallback: the page stays without slides */ });
})();
