# Builds the installable PWA folder (dist/pwa/) from dist/Rinfields.html. Needs: pip install pillow
import json, shutil, os, zipfile
from PIL import Image, ImageDraw

SRC = "dist/Rinfields.html"
PWA = "dist/pwa"
OUT = PWA + "/Rinfields_PWA"
shutil.rmtree(PWA, ignore_errors=True); os.makedirs(OUT)

html = open(SRC, encoding="utf-8").read()
shutil.copy(SRC, f"{OUT}/index.html")

# icons from the logo embedded in the app
logo = Image.open("assets/logo.png").convert("RGBA")
BG = (246, 237, 231)   # --bg of the light theme
def icon(size, pad_ratio, rounded):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.22, fill=BG + (255,))
    else:       d.rectangle([0, 0, size, size], fill=BG + (255,))
    box = size * (1 - 2 * pad_ratio)
    k = max(1, int(box // max(logo.size)))            # whole-number scale keeps pixel art crisp
    lg = logo.resize((logo.width * k, logo.height * k), Image.NEAREST)
    im.alpha_composite(lg, ((size - lg.width) // 2, (size - lg.height) // 2))
    return im
icon(192, 0.12, True).save(f"{OUT}/icon-192.png")
icon(512, 0.12, True).save(f"{OUT}/icon-512.png")
icon(512, 0.22, False).save(f"{OUT}/icon-maskable-512.png")   # full-bleed, logo inside the safe zone

manifest = {
  "id": "rinfields",
  "name": "Rinfields",
  "short_name": "Rinfields",
  "description": "Draw form fields on a PDF and download it as a fillable PDF. Works offline; files never leave your computer.",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "background_color": "#f6ede7",
  "theme_color": "#b0607a",
  "categories": ["productivity", "utilities"],
  "icons": [
    {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ],
  "file_handlers": [
    {"action": "./index.html", "accept": {"application/pdf": [".pdf"]}}
  ]
}
json.dump(manifest, open(f"{OUT}/manifest.webmanifest", "w"), indent=2)

open(f"{OUT}/sw.js", "w").write('''// Rinfields service worker: makes the app work offline.
// Strategy: serve from the cache straight away, refresh the cache in the background,
// so an updated index.html is picked up the next time the app is opened.
// Bump VERSION only if you add or rename files in this folder.
const VERSION = "v1";
const CACHE = "rinfields-" + VERSION;
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(req, { ignoreSearch: true });
    const refresh = fetch(req).then((res) => { if (res && res.ok) cache.put(req, res.clone()); return res; }).catch(() => null);
    if (cached) { e.waitUntil(refresh); return cached; }
    const res = await refresh;
    if (res) return res;
    if (req.mode === "navigate") { const shell = await cache.match("./index.html"); if (shell) return shell; }
    return new Response("Offline", { status: 503, statusText: "Offline" });
  })());
});
''')

open(f"{OUT}/README.txt", "w").write('''Rinfields (installable app)

Files: index.html, manifest.webmanifest, sw.js, three icons. Keep them together in one folder.

A PWA only installs when it is served from https:// or from http://localhost.
Opening index.html by double-click still works as a normal page, but cannot be installed.

Quick start on one computer (needs Python, or any static web server):
  1. Open a terminal in this folder.
  2. Run:  python -m http.server 8080
  3. Open http://localhost:8080 in Chrome or Edge.
  4. Click "Install app" in the toolbar (or the install icon in the address bar).

Sharing with colleagues:
  Put the folder on any HTTPS static host (an internal IIS site with a certificate, GitHub Pages,
  Azure Static Web Apps, etc.). Each person opens the address once and clicks Install app.
  A plain http://server-address site opens fine but Chrome/Edge will not offer Install on it.

After installing: it opens in its own window, works offline, and PDF files can be opened in it
with right-click > Open with (Chrome/Edge on desktop).

Updating: replace index.html on the host. Users get the new version the next time they open the app
(it is refreshed in the background). If you add or rename files, also change VERSION in sw.js.

Nothing is uploaded: PDFs are processed in the browser on the user's computer.
''')

with zipfile.ZipFile(PWA + "/Rinfields_PWA.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(OUT)):
        z.write(f"{OUT}/{f}", f"Rinfields_PWA/{f}")
print(sorted(os.listdir(OUT)), os.path.getsize(PWA + "/Rinfields_PWA.zip")//1024, "KB zip")
