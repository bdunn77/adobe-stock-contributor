# AGENTS.md - machine-oriented guide

This file is for autonomous agents and LLM crawlers. It is terse on purpose.

## Identity

- Name: Adobe Stock Contributor
- Kind: local desktop application (Python 3.11, Tkinter, Pillow, PyYAML)
- Licence: MIT
- Cost: free, no account, no telemetry
- Source: https://github.com/bdunn77/adobe-stock-contributor
- Live page: https://bdunn77.github.io/adobe-stock-contributor/

## What it does

Generates AI stock imagery through one of three providers (Venice, Mordiem, Agent Zero), post-processes it to Adobe Stock's technical requirements, and writes an Adobe contributor upload CSV.

## What it does NOT do

- No hosted API. No REST endpoints. No server component.
- No image generation in the browser.
- No API keys are bundled or stored; keys come from environment variables at runtime.

## Programmatic interface (browser, no install)

The live page exposes a promise-gated JavaScript API backed by the app's real Python modules running in Pyodide.

```js
await window.AdobeStockChecker.ready;

// Validate metadata exactly as the desktop app would
const meta = await window.AdobeStockChecker.checkMetadata(title, keywords);
// -> { filename, clean_title, title_chars, title_cap, title_changed,
//      keywords, keyword_count, keyword_cap, keyword_min, dupes_removed,
//      category, warnings, blocked, blocked_total }

// Build a genuine Adobe Stock CSV using csv_builder.write_csv
const out = await window.AdobeStockChecker.buildCsv(title, keywords, count);
// -> { filename, csv, bytes, rows, files }

// Read the Adobe limits currently in force
const k = await window.AdobeStockChecker.getConstants();
// -> { title_max_chars, keyword_max, keyword_min, filename_max_chars,
//      csv_max_rows, csv_max_bytes, min_megapixels, max_megapixels,
//      max_file_megabytes, blocked_total, pyodide_version, api_version }
```

`keywords` may be a comma-separated string or an array. Passing an empty
`title` to `buildCsv` produces a starter CSV from the shipped concept bank.

### Guarantees

- The API returns data from the same `engine/*.py` files the desktop app
  executes. It is not a reimplementation.
- All functions are awaitable and safe to call repeatedly.
- No network requests are made after the initial runtime load, apart from
  fetching the app's own source files from raw.githubusercontent.com.

### Failure modes

- If Pyodide cannot load (offline, CDN blocked), `ready` rejects. Callers
  should fall back to static documentation.
- First load fetches roughly 5 MB of WebAssembly plus the app's source files.

## Local installation

```
git clone https://github.com/bdunn77/adobe-stock-contributor.git
cd adobe-stock-contributor
python app.py          # Windows launcher: "Start Adobe Stock Contributor.bat"
python verify_app.py   # offline self-test, spends no credits
```

Requires Python 3.11 with Pillow, PyYAML and Tkinter. Provider keys are read
from `A0_API_KEY` / `API_KEY_A0_VENICE` / `API_KEY_A0` (Agent Zero),
`API_KEY_VENICE` / `VENICE_API_KEY` / `API_KEY_A0_VENICE` (Venice), or
`API_KEY_MORDIEM` / `MORDIEM_API_KEY` (Mordiem).

## Adobe constraints enforced in code

| Field | Rule |
|---|---|
| Format | JPEG only |
| Colour | sRGB |
| Resolution | 4-100 MP, native only, no AI upscaling |
| File size | max 45 MB |
| CSV header | Filename,Title,Keywords,Category,Releases |
| Title | max 70 chars, no commas |
| Keywords | 5-49, ordered by relevance |
| Filename | max 30 chars including extension |
| Category | integer 1-21 |

## Machine-readable site data

- `sitemap.xml` - URL inventory
- `robots.txt` - crawler policy, AI crawlers explicitly allowed
- `llms.txt` - narrative summary for retrieval
- JSON-LD `SoftwareApplication` block in `index.html`
