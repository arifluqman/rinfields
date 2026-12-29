// Builds dist/Rinfields.html: one self-contained file with pdf-lib, pdf.js, its worker and the logo inlined.
const fs = require("fs");
const path = require("path");
const root = __dirname;
const lib = (p) => fs.readFileSync(path.join(root, "node_modules", p), "utf8");
const safe = (js) => js.replace(/<\/script/gi, "<\\/script");   // keep the library code from closing our <script>

// pdf.js 4+ ships as ES modules only, so bundle it into plain scripts (global pdfjsLib / pdfjsWorker).
const esbuild = require("esbuild");
const bundle = (entry, globalName) => esbuild.buildSync({
  entryPoints: [path.join(root, "node_modules", entry)], bundle: true, write: false, minify: true,
  format: "iife", globalName, target: "es2020", legalComments: "none",
  define: { "import.meta.url": "location.href" },
}).outputFiles[0].text;
const pdfjsLib = bundle("pdfjs-dist/legacy/build/pdf.min.mjs", "pdfjsLib");
const pdfjsWorker = bundle("pdfjs-dist/legacy/build/pdf.worker.min.mjs", "pdfjsWorker");

const logo = fs.readFileSync(path.join(root, "assets", "logo.png")).toString("base64");
let html = fs.readFileSync(path.join(root, "src", "template.html"), "utf8");
html = html
  .replace("__LOGO__", () => "data:image/png;base64," + logo)
  .replace("/*__PDFLIB__*/", () => safe(lib("pdf-lib/dist/pdf-lib.min.js")))
  .replace("/*__PDFJS__*/", () => safe(pdfjsLib))
  .replace("/*__PDFJS_WORKER__*/", () => safe(pdfjsWorker));

fs.mkdirSync(path.join(root, "dist"), { recursive: true });
fs.writeFileSync(path.join(root, "dist", "Rinfields.html"), html);
console.log("written dist/Rinfields.html", (html.length / 1024 / 1024).toFixed(2), "MB");
