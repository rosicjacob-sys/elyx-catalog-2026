let activeLive = "all", activeQa = "all", activeCat = "all", curUrl = "", curFname = "";

function applyFilters() {
  const qEl = document.getElementById("q");
  const q = qEl ? (qEl.value || "").trim().toLowerCase() : "";
  let shown = 0;
  document.querySelectorAll(".prow, .fixcard").forEach(row => {
    const okL = activeLive === "all" || (activeLive === "live" ? row.dataset.live === "1" : row.dataset.live === "0");
    const okQ2 = activeQa === "all" || (activeQa === "qa" ? row.dataset.qa === "1" : row.dataset.tpl === activeQa);
    const okC = activeCat === "all" || row.dataset.cat === activeCat;
    const okQ = !q || (row.dataset.search || "").includes(q);
    const vis = okL && okQ2 && okC && okQ;
    row.classList.toggle("hidden", !vis);
    if (vis) shown++;
  });
  const el = document.getElementById("visCount");
  if (el) el.textContent = document.body.dataset.page === "fixes" ? (shown + " QA-fixed images") : (shown + " product sets (" + (shown * 6) + " images)");
}

const CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1); t[n] = c >>> 0; }
  return t;
})();
const crc32 = b => { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };

function buildStoreZip(entries) {
  const enc = new TextEncoder(), lp = [], cp = []; let off = 0;
  for (const e of entries) {
    const nb = enc.encode(e.arcname), d = e.bytes, crc = crc32(d), sz = d.length;
    const lh = new ArrayBuffer(30), lv = new DataView(lh);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint16(6, 0x0800, true);
    lv.setUint32(14, crc, true); lv.setUint32(18, sz, true); lv.setUint32(22, sz, true); lv.setUint16(26, nb.length, true);
    lp.push(new Uint8Array(lh), nb, d);
    const ch = new ArrayBuffer(46), cv = new DataView(ch);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint16(8, 0x0800, true);
    cv.setUint32(16, crc, true); cv.setUint32(20, sz, true); cv.setUint32(24, sz, true); cv.setUint16(28, nb.length, true); cv.setUint32(42, off, true);
    cp.push(new Uint8Array(ch), nb); off += 30 + nb.length + sz;
  }
  let cd = 0; cp.forEach(p => cd += p.length);
  const eo = new ArrayBuffer(22), ev = new DataView(eo);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, entries.length, true); ev.setUint16(10, entries.length, true);
  ev.setUint32(12, cd, true); ev.setUint32(16, off, true);
  return new Blob([...lp, ...cp, new Uint8Array(eo)], { type: "application/zip" });

async function downloadProductZip(btn) {
  const orig = btn.textContent; btn.disabled = true; btn.textContent = "Packing 6 images...";
  try {
    const files = JSON.parse(btn.dataset.files || "[]"), folder = btn.dataset.folder || "elyx-product";
    const entries = await Promise.all(files.map(async f => {
      const r = await fetch(f.path); if (!r.ok) throw new Error(f.path);
      return { arcname: folder + "/" + f.name, bytes: new Uint8Array(await r.arrayBuffer()) };
    }));
    const url = URL.createObjectURL(buildStoreZip(entries));
    const a = document.createElement("a"); a.href = url; a.download = btn.dataset.zipname || (folder + ".zip");
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    btn.textContent = "Downloaded!"; setTimeout(() => { btn.textContent = orig; btn.disabled = false; }, 1500);
  } catch (err) { console.error(err); btn.textContent = "Retry ZIP"; btn.disabled = false; }
}

async function downloadLightboxAsPng() {
  if (!curUrl) return;
  const btn = document.getElementById("lbPng"), prev = btn.textContent; btn.textContent = "Converting 2K PNG...";
  try {
    const img = new Image(); img.crossOrigin = "anonymous";
    await new Promise((res, rej) => { img.onload = res; img.onerror = rej; img.src = curUrl; });
    const c = document.createElement("canvas"); c.width = img.naturalWidth; c.height = img.naturalHeight;
    c.getContext("2d").drawImage(img, 0, 0);
    const blob = await new Promise(res => c.toBlob(res, "image/png"));
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = curFname.replace(/\.webp$/i, ".png");
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 5000);
  } finally { btn.textContent = prev; }
}

document.addEventListener("click", e => {
  const l = e.target.closest("[data-lfilter]");
  if (l) { document.querySelectorAll("[data-lfilter]").forEach(x => x.classList.remove("active")); l.classList.add("active"); activeLive = l.dataset.lfilter; applyFilters(); return; }
  const qf = e.target.closest("[data-qafilter]");
  if (qf) { document.querySelectorAll("[data-qafilter]").forEach(x => x.classList.remove("active")); qf.classList.add("active"); activeQa = qf.dataset.qafilter; applyFilters(); return; }
  const pz = e.target.closest(".pzip-btn"); if (pz) { downloadProductZip(pz); return; }
  const z = e.target.closest("[data-zoom]");
  if (z) {
    curUrl = z.dataset.zoom; curFname = z.dataset.fname || "image.webp";
    document.getElementById("lbImg").src = curUrl;
    document.getElementById("lbCap").textContent = z.dataset.cap || curFname;
    const dl = document.getElementById("lbWebp"); dl.href = curUrl; dl.download = curFname;
    document.getElementById("lightbox").classList.add("open"); return;
  }
  if (e.target.id === "lbPng") { downloadLightboxAsPng(); return; }
  if (e.target.id === "lightbox" || e.target.id === "lbClose") document.getElementById("lightbox").classList.remove("open");
});
const qInput = document.getElementById("q"); if (qInput) qInput.addEventListener("input", applyFilters);
const catSel = document.getElementById("catSel"); if (catSel) catSel.addEventListener("change", e => { activeCat = e.target.value; applyFilters(); });
document.addEventListener("keydown", e => { if (e.key === "Escape") document.getElementById("lightbox").classList.remove("open"); });
applyFilters();

}
