# Rinfields

*A PDF field designer.*

Draw form fields on any PDF in your browser and download it as a **fillable PDF** (AcroForm) with the field names you chose. Your code can then fill it by name.

Everything runs locally. The PDF is never uploaded. It ships as a single HTML file, and it can also be installed as an offline app.

![Rinfields](docs/screenshot.png)

## Features

- **Draw fields** on the page: text, checkbox, radio option, and image/signature box. Set name, font, size, alignment, wrap, border and background.
- **Radio groups**: options that share a group name are exclusive, each with its own value.
- **Select many**: box-select with the Select tool (or Shift-drag), then copy, paste, duplicate, delete, align, distribute, or change kind and style for all of them at once.
- **Editing aids**: undo/redo, snapping to other fields, page edges and a grid, zoom and fit-to-width.
- **Open a fillable PDF** and its existing fields are loaded for editing.
- **Preview**: type into the fields, tick boxes and add a test image before you export.
- **Save and load layouts** as JSON, so the same layout can be reapplied to a new version of a PDF.
- Light and dark theme. Installable as an app (PWA) that works offline.

## Use it

**Quickest:** build the single file (see below) and open `dist/Rinfields.html` in Chrome or Edge. No server and no install needed.

**As an installed app:** the PWA must be served over HTTPS or from `localhost`. After you enable GitHub Pages for this repo (see below), open the Pages address once and click **Install app**. After that it opens in its own window and works offline. On desktop Chrome and Edge you can also right-click a PDF and choose Open with (this path has only been tested with a simulated launch).

## Build

You need Node 18+. The PWA step also needs Python 3 with Pillow.

```bash
npm install
npm run build          # dist/Rinfields.html  (one self-contained file)
npm run build:pwa      # also builds dist/pwa/Rinfields_PWA/ (installable folder + zip)
```

To try the PWA locally: `cd dist/pwa/Rinfields_PWA && python -m http.server 8080`, then open `http://localhost:8080`.

The logo is `assets/logo.png`: Rin, pixel art on a transparent background (32 x 27 px), drawn at 2x in the header with a little bop. Click her to pause. To use your own image, replace that file and adjust the `.rin` sizes in `src/template.html`, then rebuild. The installable app's icons are made from the same file.

## Publish with GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and deploys the PWA on every push to `main`.
One-time setup: **Settings > Pages > Build and deployment > Source: GitHub Actions**.

## Filling the exported PDF from code

Field names are exactly what you set in the designer, so any library that fills AcroForm fields by name can use the exported PDF (iText, PDFBox, pypdf, and so on). One example, with iTextSharp 5 in C#:

```csharp
var form = stamper.AcroFields;
form.SetField("FullName", "Jane Tan");
form.SetField("Reading", "Yes");        // checkbox: "Yes" ticks it, "Off" clears it
form.SetField("ContactBy", "Email");    // radio group: set the option value
```

Image/signature fields are exported as empty push buttons. They mark where a picture goes: read the box with `form.GetFieldPositions("Signature")` and draw your image there.

## Status and limits

- Tested in headless Chromium with an automated smoke test (`python tests/smoke.py`), and exported files were checked with PyMuPDF and pypdf.
- **Not yet tested against iTextSharp or iText** by the author. Please open an issue if a field does not fill as expected.
- Text positions in Preview are the browser's approximation, so small differences from a real fill are normal.
- The designer does not create digital-signature fields.

## Tests

```bash
pip install -r tests/requirements.txt
python -m playwright install chromium
npm run build && npm test
```

## Credits

Rin, the mascot, is an original character by @heyakariin.

## Licence

MIT, see [LICENSE](LICENSE). Third-party licences are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `third_party/`.
