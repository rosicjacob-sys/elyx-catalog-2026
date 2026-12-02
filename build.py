# Render Static Site Build Script for ELYX ONLY (https://elyx-catalog-2026.onrender.com)
# Builds:
#   1) downloads/Elyx-Product-Images-53-Products-2026-12-01.zip (ALL 318 final QA-verified 2K images + MANIFEST.csv + README.txt)
#   2) downloads/Elyx-QA-Fixed-Images-43-Fixes-2026-12-01.zip   (43 QA-fixed images only + MANIFEST.csv + README.txt)
#   3) index.html        (Elyx-Only Full 53-Product / 318-Image Portal — ZERO BioNova, SHA-256 ?v= cache-busters)
#   4) elyx-fixes.html   (43 QA-Fixed Elyx Images gallery + change log + Fixes-Only ZIP)
#   5) copper-blue.html  (24 Elyx Copper-Blue Uniformity Board: GHK-Cu, GLOW, KLOW, AHK-Cu x 6 templates)

import os, io, csv, json, html, zipfile, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(ROOT, "catalog-meta.json"), encoding="utf-8"))
FIXES = json.load(open(os.path.join(ROOT, "elyx-fixes-meta.json"), encoding="utf-8"))
IMAGES_DIR = os.path.join(ROOT, "images", "elyx")
DOWNLOADS_DIR = os.path.join(ROOT, "downloads")

RUN_DATE = META["runDate"]
TEMPLATES = META["templates"]
PRODUCTS = META["products"]
FIXED_KEYS = {(x["id"], x["tpl"]): x["reason"] for x in FIXES["items"]}
FIXED_PIDS = {x["id"] for x in FIXES["items"]}

FULL_ZIP = f"Elyx-Product-Images-{len(PRODUCTS)}-Products-{RUN_DATE}.zip"
FIX_ZIP = f"Elyx-QA-Fixed-Images-{len(FIXES['items'])}-Fixes-{RUN_DATE}.zip"

def esc(s):
    return html.escape(str(s), quote=True).replace("\u2014", ",").replace("\u2013", "-")

def vhash(fp):
    return hashlib.sha256(open(fp, "rb").read()).hexdigest()[:8] if os.path.exists(fp) else "0"

def build_full_zip():
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
    zp = os.path.join(DOWNLOADS_DIR, FULL_ZIP)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["brand","product_folder","product_name","slug","size","category","store_status","template_code","template_name","filename","relative_path","appearance","formula","coa_batch","coa_purity","qa_fixed","file_size_kb"])
    readme = [
        f"ELYX AMINOS - FINAL QA-VERIFIED FULL PRODUCT IMAGE LIBRARY ({RUN_DATE})",
        "Store: elyxaminos.com (sdbz0f-6s.myshopify.com)",
        f"Contents: {len(PRODUCTS)} products x {len(TEMPLATES)} Locked Templates = {len(PRODUCTS)*len(TEMPLATES)} full 2048x2048 2K images",
        f"QA Verified: All 318 images audited by WinRT OCR + authentic live Elyx vial geometry; {len(FIXES['items'])} images regenerated & verified.",
        "",
        "FOLDER STRUCTURE: elyx/{product-slug}-{size}/{product-slug}-{size}-{template-name}-2026-12-01.webp",
        "TEMPLATES: T0 main-white | T1 multi-angle | T2 brand-standard | T3 ice-storage | T4 cad-plate | T5 watch-glass",
        "GOLDEN RULES: Zero 'cake' wording, bottom-25% gravity fill, uniform cerulean copper-blue (#1275C5), zero BioNova/Lexar/city leaks.",
    ]
    cnt = 0
    with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zf:
        for p in sorted(PRODUCTS, key=lambda x: x["slug"]):
            slug, sz, name = p["slug"], p["elyxSize"], p["elyxName"]
            folder = f"{slug}-{sz}"
            status = "Live on Elyx" if p["onElyx"] else "Expanded Catalog"
            coa = p.get("elyxCoa")
            for tpl in TEMPLATES:
                fn = f"{slug}-{sz}-{tpl['slug']}-{RUN_DATE}.webp"
                dp = os.path.join(IMAGES_DIR, folder, fn)
                if not os.path.exists(dp): raise FileNotFoundError(dp)
                arc = f"elyx/{folder}/{fn}"
                zf.write(dp, arcname=arc)
                cnt += 1
                w.writerow(["Elyx", folder, name, slug, sz, p["category"], status, tpl["code"], tpl["slug"], fn, arc, p["appearance"], p["formula"], coa["batch"] if coa else "", coa["purity"] if coa else "", "YES" if (p["id"], tpl["code"]) in FIXED_KEYS else "", round(os.path.getsize(dp)/1024.0, 1)])
        zf.writestr("elyx/MANIFEST.csv", buf.getvalue().encode("utf-8"))
        zf.writestr("elyx/README.txt", "\n".join(readme).encode("utf-8"))
    sb = os.path.getsize(zp)
    print(f"built {FULL_ZIP}: {cnt} images ({sb/1048576:.1f} MB)")
    return {"name": FULL_ZIP, "href": f"downloads/{FULL_ZIP}", "mb": f"{sb/1048576:.1f} MB", "count": cnt}

def build_fixes_zip():
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
    zp = os.path.join(DOWNLOADS_DIR, FIX_ZIP)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["brand","product_folder","product_name","size","template_code","template_name","filename","qa_fix_applied","file_size_kb"])
    cnt = 0
    with zipfile.ZipFile(zp, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zf:
        for it in FIXES["items"]:
            dp = os.path.join(IMAGES_DIR, it["folder"], it["filename"])
            if not os.path.exists(dp): raise FileNotFoundError(dp)
            arc = f"elyx-fixes/{it['folder']}/{it['filename']}"
            zf.write(dp, arcname=arc)
            cnt += 1
            w.writerow(["Elyx", it["folder"], it["name"], it["size"], it["tpl"], it["tplSlug"], it["filename"], it["reason"], round(os.path.getsize(dp)/1024.0, 1)])
        zf.writestr("elyx-fixes/MANIFEST.csv", buf.getvalue().encode("utf-8"))
        zf.writestr("elyx-fixes/README.txt", f"ELYX QA-FIXED IMAGES ONLY ({cnt} images, {RUN_DATE})\nAll {cnt} images regenerated using authentic live Elyx vial references + verified via WinRT OCR & geometry gate.\n".encode("utf-8"))
    sb = os.path.getsize(zp)
    print(f"built {FIX_ZIP}: {cnt} images ({sb/1048576:.1f} MB)")
    return {"name": FIX_ZIP, "href": f"downloads/{FIX_ZIP}", "mb": f"{sb/1048576:.1f} MB", "count": cnt}

LIGHTBOX = """<div class="lightbox" id="lightbox" role="dialog" aria-modal="true">
  <button type="button" class="lbclose" id="lbClose">Close (Esc)</button>
  <img id="lbImg" src="" alt=""><div class="lbcap" id="lbCap"></div>
  <div class="lb-actions">
    <a class="lbbtn primary" id="lbWebp" href="#" download>Download Full 2K WebP</a>
    <button type="button" class="lbbtn" id="lbPng">Download Full 2K PNG</button>
  </div>
</div>"""

def render_catalog_rows():
    rows = []
    for p in PRODUCTS:
        slug, sz, name, is_live, coa = p["slug"], p["elyxSize"], p["elyxName"], p["onElyx"], p.get("elyxCoa")
        folder, cells, flist, fx_n = f"{slug}-{sz}", [], [], 0
        for tpl in TEMPLATES:
            fn = f"{slug}-{sz}-{tpl['slug']}-{RUN_DATE}.webp"
            dp = os.path.join(IMAGES_DIR, folder, fn)
            vh = vhash(dp)
            frel, trel = f"images/elyx/{folder}/{fn}?v={vh}", f"thumbs/elyx/{folder}/{fn}?v={vh}"
            kb = f"{os.path.getsize(dp)/1024.0:.0f} KB" if os.path.exists(dp) else ""
            flist.append({"path": frel, "name": fn})
            is_fx = (p["id"], tpl["code"]) in FIXED_KEYS
            if is_fx: fx_n += 1
            fx_tag = '<span class="fixtag">QA FIXED</span>' if is_fx else ""
            cap = f"Elyx {name} {sz} | {tpl['code']} {tpl['title']}"
            cells.append(f'<div class="cell{" fixed" if is_fx else ""}" data-tpl="{tpl["code"]}"><div class="ctop"><span class="tcode {tpl["code"]}">{tpl["code"]}</span><span class="tslug">{esc(tpl["slug"])}</span>{fx_tag}<span class="fsize">{kb}</span></div><div class="imgbox"><button type="button" class="imgbtn" data-zoom="{esc(frel)}" data-fname="{esc(fn)}" data-cap="{esc(cap)}"><img loading="lazy" decoding="async" src="{esc(trel)}" alt="{esc(fn)}"></button></div><div class="cfoot"><code class="fname" title="{esc(fn)}">{esc(fn)}</code><a class="dl1" href="{esc(frel)}" download="{esc(fn)}">2K</a></div></div>')
        fjson = esc(json.dumps(flist, separators=(",", ":")))
        coa_h = f'<span class="coabadge">COA {esc(coa["purity"])} ({esc(coa["batch"])})</span>' if coa else ""
        qa_h = f'<span class="qabadge">{fx_n} QA-Fixed</span>' if fx_n else ""
        orig_h = '<span class="orig live">Live on Elyx</span>' if is_live else '<span class="orig exp">Expanded Catalog</span>'
        srch = esc(f"elyx {p['id']} {p['displayName']} {name} {sz} {p['category']} {folder}".lower())
        rows.append(f'<section class="prow" data-cat="{esc(p["category"])}" data-live="{"1" if is_live else "0"}" data-qa="{"1" if fx_n else "0"}" data-search="{srch}"><div class="phead"><div class="pleft"><span class="bchip">Elyx</span><h3>{esc(name)} <span class="sz">{esc(sz)}</span></h3><span class="cat">{esc(p["category"])}</span>{orig_h}{coa_h}{qa_h}</div><div class="pright"><span class="folder-tag">/elyx/{esc(folder)}/</span><button type="button" class="pzip-btn" data-zipname="elyx-{esc(folder)}-{RUN_DATE}.zip" data-folder="{esc(folder)}" data-files="{fjson}">Download Product ZIP (6)</button></div></div><div class="grid6">{"".join(cells)}</div></section>')
    return "".join(rows)



def build_index(fz, xz):
    cats = sorted({p["category"] for p in PRODUCTS})
    cat_opts = f'<option value="all">All Categories ({len(cats)})</option>' + "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cats)
    live_n = sum(1 for p in PRODUCTS if p["onElyx"])
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Elyx Final QA-Verified Product Image Catalog (318 Images, 2K)</title><link rel="stylesheet" href="assets/style.css"></head>
<body data-page="catalog"><header class="top"><div class="wrap">
  <div class="top-bar">
    <div><h1>Elyx Final QA-Verified Product Image Library</h1><p class="sub">100% Elyx-only standalone portal. All 53 Elyx compounds x 6 locked Golden Templates (T0 to T5) = 318 final 2048x2048 2K images after authentic live-vial label QA (43 images regenerated and verified, zero BioNova mixups).</p></div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
      <a class="nav-link gold" href="elyx-fixes.html">View 43 QA-Fixed Images Only</a>
      <a class="nav-link" href="copper-blue.html"><span class="copper-dot"></span>24 Copper-Blue Board</a>
      <a class="nav-link" href="https://elyx-pricing-matrix-2026.onrender.com" target="_blank" rel="noopener">Elyx Pricing Sheet</a>
      <a class="nav-link" href="https://bionova-pricing-matrix-2026.onrender.com" target="_blank" rel="noopener">10-Brand Pricing</a>
      <a class="nav-link" href="https://promo-desk.onrender.com/stores/elyx/products" target="_blank" rel="noopener">Promo Desk Elyx</a>
    </div>
  </div>
  <div class="zip-hero">
    <a class="zip-card primary" href="{esc(fz['href'])}" download="{esc(fz['name'])}"><div><div class="zeyebrow">Complete Final Elyx Catalog (All 53 Products, Post-QA)</div><h2>Download ALL 318 Final Elyx Images (.ZIP)</h2><div class="zmeta">53 product folders &middot; 318 full 2048x2048 images &middot; MANIFEST.csv &amp; README.txt</div><div class="zfile">{esc(fz['name'])}</div></div><div class="zip-cta">Download Full ZIP<small>{esc(fz['mb'])}</small></div></a>
    <a class="zip-card fixes" href="{esc(xz['href'])}" download="{esc(xz['name'])}"><div><div class="zeyebrow">QA Fixes Delta Package Only (43 Updated Images)</div><h2>Download 43 QA-Fixed Elyx Images (.ZIP)</h2><div class="zmeta">15 T0 labels + 19 T1 3-vial sets + 3 T4 CAD + 3 T3 Ice + 2 T2 + 1 T5</div><div class="zfile">{esc(xz['name'])}</div></div><div class="zip-cta">Download Fixes ZIP<small>{esc(xz['mb'])}</small></div></a>
  </div>
  <div class="stats">
    <div class="stat"><b>318</b><span>final Elyx 2K images</span></div>
    <div class="stat"><b>53</b><span>Elyx products ({live_n} live + {len(PRODUCTS)-live_n} expanded)</span></div>
    <div class="stat"><b>43</b><span>images regenerated &amp; QA-verified</span></div>
    <div class="stat"><b>{esc(fz['mb'])}</b><span>Full 318-image ZIP</span></div>
    <div class="stat"><b>{esc(xz['mb'])}</b><span>43 Fixes-only ZIP</span></div>
  </div>
</div></header>
<div class="toolbar"><div class="inner"><div class="filters">
  <button type="button" class="fbtn active" data-lfilter="all">All Elyx ({len(PRODUCTS)})</button>
  <button type="button" class="fbtn" data-lfilter="live">Live on Elyx ({live_n})</button>
  <button type="button" class="fbtn" data-lfilter="exp">Expanded ({len(PRODUCTS)-live_n})</button>
  <button type="button" class="fbtn active" data-qafilter="all">All Products</button>
  <button type="button" class="fbtn" data-qafilter="qa">QA-Updated ({len(FIXED_PIDS)})</button>
  <select id="catSel" class="fsel" aria-label="Category">{cat_opts}</select>
</div><div class="filters"><span class="vis-count" id="visCount"></span><input type="search" id="q" class="search" placeholder="Search Elyx compound, size, folder..."></div></div></div>
<div class="wrap">{render_catalog_rows()}</div>{LIGHTBOX}<script src="assets/app.js"></script></body></html>"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
    print(f"wrote index.html ({len(page)} bytes)")

def build_fixes_page(xz):
    cards = []
    for it in FIXES["items"]:
        dp = os.path.join(IMAGES_DIR, it["folder"], it["filename"])
        vh = vhash(dp)
        frel = f"images/elyx/{it['folder']}/{it['filename']}?v={vh}"
        trel = f"thumbs/elyx/{it['folder']}/{it['filename']}?v={vh}"
        kb = f"{os.path.getsize(dp)/1024.0:.0f} KB" if os.path.exists(dp) else ""
        cap = f"Elyx {it['name']} {it['size']} | {it['tpl']} {it['tplSlug']} | {it['reason']}"
        srch = esc(f"elyx {it['id']} {it['name']} {it['size']} {it['tpl']} {it['tplSlug']} {it['reason']}".lower())
        cards.append(f'<article class="cell fixed fixcard" data-live="1" data-cat="all" data-tpl="{it["tpl"]}" data-qa="1" data-search="{srch}"><div class="ctop"><span class="tcode {it["tpl"]}">{it["tpl"]}</span><span class="tslug">{esc(it["name"])} {esc(it["size"])}</span><span class="fsize">{kb}</span></div><div class="imgbox"><button type="button" class="imgbtn" data-zoom="{esc(frel)}" data-fname="{esc(it["filename"])}" data-cap="{esc(cap)}"><img loading="lazy" decoding="async" src="{esc(trel)}" alt="{esc(it["filename"])}"></button></div><div class="reason"><strong>QA Fix:</strong> {esc(it["reason"])}</div><div class="cfoot"><code class="fname" title="{esc(it["filename"])}">{esc(it["filename"])}</code><a class="dl1" href="{esc(frel)}" download="{esc(it["filename"])}">2K</a></div></article>')
    cnts = {t: sum(1 for x in FIXES["items"] if x["tpl"] == t) for t in ["T0","T1","T2","T3","T4","T5"]}
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Elyx QA-Fixed Images Only ({len(FIXES['items'])} Fixes + ZIP)</title><link rel="stylesheet" href="assets/style.css"></head>
<body data-page="fixes"><header class="top"><div class="wrap">
  <div class="top-bar">
    <div><h1>Elyx QA-Fixed Images Only ({len(FIXES['items'])} Verified Fixes)</h1><p class="sub">Every defective Elyx image regenerated using authentic live Elyx vial references + verified via WinRT OCR and 3-vial label checks. Merged into the main 318-image Elyx ZIP and packaged below as a standalone fixes-only ZIP.</p></div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
      <a class="nav-link gold" href="index.html">Back to All 318 Elyx Images</a>
      <a class="nav-link" href="copper-blue.html"><span class="copper-dot"></span>24 Copper-Blue Board</a>
    </div>
  </div>
  <div class="zip-hero">
    <a class="zip-card fixes" href="{esc(xz['href'])}" download="{esc(xz['name'])}"><div><div class="zeyebrow">Elyx QA Fixes Delta Only ({len(FIXES['items'])} Images)</div><h2>Download ALL {len(FIXES['items'])} QA-Fixed Images (.ZIP)</h2><div class="zmeta">15 T0 + 19 T1 + 3 T4 + 3 T3 + 2 T2 + 1 T5 &middot; MANIFEST.csv included</div><div class="zfile">{esc(xz['name'])}</div></div><div class="zip-cta">Download Fixes ZIP<small>{esc(xz['mb'])}</small></div></a>
    <a class="zip-card primary" href="downloads/{esc(FULL_ZIP)}" download="{esc(FULL_ZIP)}"><div><div class="zeyebrow">Need the Full 53-Product Library Instead?</div><h2>Download ALL 318 Final Elyx Images (.ZIP)</h2><div class="zmeta">Already includes all {len(FIXES['items'])} QA-verified fixes merged cleanly into 53 product folders</div><div class="zfile">{esc(FULL_ZIP)}</div></div><div class="zip-cta">Download All 318<small>Full Catalog</small></div></a>
  </div>
</div></header>
<div class="toolbar"><div class="inner"><div class="filters">
  <button type="button" class="fbtn active" data-qafilter="all">All Fixes ({len(FIXES['items'])})</button>
  <button type="button" class="fbtn" data-qafilter="T0">T0 Main ({cnts['T0']})</button>
  <button type="button" class="fbtn" data-qafilter="T1">T1 3-Vial ({cnts['T1']})</button>
  <button type="button" class="fbtn" data-qafilter="T2">T2 Card ({cnts['T2']})</button>
  <button type="button" class="fbtn" data-qafilter="T3">T3 Ice ({cnts['T3']})</button>
  <button type="button" class="fbtn" data-qafilter="T4">T4 CAD ({cnts['T4']})</button>
  <button type="button" class="fbtn" data-qafilter="T5">T5 Watch ({cnts['T5']})</button>
</div><div class="filters"><span class="vis-count" id="visCount"></span><input type="search" id="q" class="search" placeholder="Search fixed compound or reason..."></div></div></div>
<div class="wrap"><div class="grid4">{"".join(cards)}</div></div>{LIGHTBOX}<script src="assets/app.js"></script></body></html>"""
    open(os.path.join(ROOT, "elyx-fixes.html"), "w", encoding="utf-8").write(page)
    print(f"wrote elyx-fixes.html ({len(page)} bytes)")

def build_copper_page():
    cu_ids = ["ghk-cu", "glow", "klow", "ahk-cu"]
    rows = []
    for pid in cu_ids:
        p = next(x for x in PRODUCTS if x["id"] == pid)
        slug, sz, name = p["slug"], p["elyxSize"], p["elyxName"]
        folder, cells = f"{slug}-{sz}", []
        for tpl in TEMPLATES:
            fn = f"{slug}-{sz}-{tpl['slug']}-{RUN_DATE}.webp"
            dp = os.path.join(IMAGES_DIR, folder, fn)
            vh = vhash(dp)
            frel, trel = f"images/elyx/{folder}/{fn}?v={vh}", f"thumbs/elyx/{folder}/{fn}?v={vh}"
            cells.append(f'<div class="cell"><div class="ctop"><span class="tcode {tpl["code"]}">{tpl["code"]}</span><span class="tslug">{esc(tpl["slug"])}</span></div><div class="imgbox"><button type="button" class="imgbtn" data-zoom="{esc(frel)}" data-fname="{esc(fn)}" data-cap="Elyx {esc(name)} {esc(sz)} | {tpl["code"]}"><img loading="lazy" src="{esc(trel)}" alt="{esc(fn)}"></button></div><div class="cfoot"><code class="fname">{esc(fn)}</code><a class="dl1" href="{esc(frel)}" download="{esc(fn)}">2K</a></div></div>')
        rows.append(f'<section class="prow"><div class="phead"><div class="pleft"><span class="bchip">Elyx Copper-Blue</span><h3>{esc(name)} <span class="sz">{esc(sz)}</span></h3><span class="cat">Locked #1275C5 / H=207.5 deg</span></div></div><div class="grid6">{"".join(cells)}</div></section>')
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Elyx Copper-Blue Uniformity Board (24 Images)</title><link rel="stylesheet" href="assets/style.css"></head>
<body><header class="top"><div class="wrap"><div class="top-bar"><div><h1>Elyx Copper-Blue Uniformity Board (24 Images)</h1><p class="sub">All 4 copper-peptide compounds (GHK-Cu, GLOW, KLOW, AHK-Cu) x 6 locked templates harmonized to uniform cerulean copper-blue (#1275C5 / H=207.5 deg).</p></div><a class="nav-link gold" href="index.html">Back to All 318 Elyx Images</a></div></div></header><div class="wrap">{"".join(rows)}</div>{LIGHTBOX}<script src="assets/app.js"></script></body></html>"""
    open(os.path.join(ROOT, "copper-blue.html"), "w", encoding="utf-8").write(page)
    print(f"wrote copper-blue.html ({len(page)} bytes)")

if __name__ == "__main__":
    fz = build_full_zip()
    xz = build_fixes_zip()
    build_index(fz, xz)
    build_fixes_page(xz)
    build_copper_page()
    print("ELYX STANDALONE BUILD COMPLETE")

