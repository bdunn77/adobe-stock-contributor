/* Live compliance checker.
 *
 * Loads the app's REAL engine/metadata.py and config.yaml into Pyodide (CPython
 * compiled to WebAssembly) and calls build_metadata() directly. Nothing here
 * reimplements the validation rules - if the app's rules change, this page's
 * output changes with them, because it is reading the same file from GitHub.
 */

(function () {
  'use strict';

  var PYODIDE_VERSION = 'v0.26.2';
  var PYODIDE_CDN = 'https://cdn.jsdelivr.net/pyodide/' + PYODIDE_VERSION + '/full/';
  var RAW = 'https://raw.githubusercontent.com/bdunn77/adobe-stock-contributor/main/';

  var btn = document.getElementById('run');
  var statusEl = document.getElementById('status');
  var resultEl = document.getElementById('result');
  var titleEl = document.getElementById('in-title');
  var kwEl = document.getElementById('in-keywords');

  var pyodide = null;
  var ready = false;

  /* ---------------------------------------------------------------
   * Programmatic API for agents, scripts and LLM tool-callers.
   * Defined before boot() so callers can await readiness instead of
   * racing the runtime. Backed by the same real Python modules the
   * desktop app executes - never a reimplementation.
   * ------------------------------------------------------------- */
  var apiResolve, apiReject;
  var apiReady = new Promise(function (res, rej) { apiResolve = res; apiReject = rej; });
  apiReady.catch(function () { /* consumers handle it; avoid unhandled-rejection noise */ });

  function callPy(fnName, args) {
    var fn = pyodide.globals.get(fnName);
    try {
      return JSON.parse(fn.apply(null, args));
    } finally {
      fn.destroy();
    }
  }

  function asKeywordString(kw) {
    if (Array.isArray(kw)) return kw.join(', ');
    return kw == null ? '' : String(kw);
  }

  window.AdobeStockChecker = {
    api_version: '1.0.0',
    ready: apiReady,

    /* Validate a title and keyword set against Adobe's rules. */
    checkMetadata: function (title, keywords) {
      return apiReady.then(function () {
        return callPy('check', [String(title == null ? '' : title), asKeywordString(keywords)]);
      });
    },

    /* Build a genuine Adobe Stock CSV with csv_builder.write_csv. */
    buildCsv: function (title, keywords, count) {
      return apiReady.then(function () {
        var data = callPy('build_starter_csv', [
          count || 1,
          String(title == null ? '' : title),
          asKeywordString(keywords)
        ]);
        var bin = atob(data.b64);
        var bytes = new Uint8Array(bin.length);
        for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        return {
          filename: data.filename,
          csv: new TextDecoder('utf-8').decode(bytes),
          bytes: data.bytes,
          rows: data.rows,
          files: data.files
        };
      });
    },

    /* The Adobe limits currently in force, read from config.yaml. */
    getConstants: function () {
      return apiReady.then(function () {
        return callPy('get_constants', []);
      });
    }
  };

  function setStatus(text, kind) {
    statusEl.textContent = text;
    statusEl.className = 'status' + (kind ? ' ' + kind : '');
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* Load Pyodide, then pull the app's real modules into its virtual FS. */
  async function boot() {
    setStatus('Loading Python runtime (about 5 MB, first load only)...');

    var script = document.createElement('script');
    script.src = PYODIDE_CDN + 'pyodide.js';

    await new Promise(function (resolve, reject) {
      script.onload = resolve;
      script.onerror = function () { reject(new Error('Could not load the Python runtime from the CDN.')); };
      document.head.appendChild(script);
    });

    pyodide = await loadPyodide({ indexURL: PYODIDE_CDN });

    setStatus('Fetching the app\u2019s validation modules...');

    // PyYAML is a bundled Pyodide package - it reads the same config.yaml
    // the desktop app reads, so the blocked-term list cannot drift.
    await pyodide.loadPackage('pyyaml');

    var files = {
      '/app/engine/metadata.py': RAW + 'engine/metadata.py',
      '/app/engine/csv_builder.py': RAW + 'engine/csv_builder.py',
      '/app/engine/concepts.py': RAW + 'engine/concepts.py',
      '/app/config.yaml': RAW + 'config.yaml'
    };

    for (var path in files) {
      var res = await fetch(files[path], { cache: 'no-cache' });
      if (!res.ok) throw new Error('Could not fetch ' + files[path] + ' (HTTP ' + res.status + ')');
      var text = await res.text();
      var dir = path.substring(0, path.lastIndexOf('/'));
      try { pyodide.FS.mkdirTree(dir); } catch (e) { /* already exists */ }
      pyodide.FS.writeFile(path, text);
    }

    pyodide.runPython([
      'import sys, json, yaml, base64, os',
      'sys.path.insert(0, "/app/engine")',
      'import metadata, csv_builder, concepts',
      'with open("/app/config.yaml") as fh:',
      '    _cfg = yaml.safe_load(fh)',
      'GUARDS = _cfg["metadata_guards"]',
      'COMPLIANCE = _cfg["compliance"]',
      'BLOCKED_TOTAL = sum(len(GUARDS.get(k) or []) for k in ("blocked_phrases", "blocked_names", "blocked_brands"))',
      '',
      'def check(title, keywords, category=3, concept_id="demo_concept", index=1):',
      '    concept = {',
      '        "id": concept_id,',
      '        "title": title,',
      '        "keywords": [k.strip() for k in keywords.split(",") if k.strip()],',
      '        "category": int(category),',
      '    }',
      '    row = metadata.build_metadata(',
      '        concept, index, GUARDS,',
      '        title_max_chars=COMPLIANCE["title_max_chars"],',
      '        keyword_max=COMPLIANCE["keyword_max"],',
      '        filename_max_chars=COMPLIANCE["filename_max_chars"],',
      '    )',
      '    raw_title = title',
      '    raw_kw = concept["keywords"]',
      '    raw_hits = metadata.find_blocked(raw_title, GUARDS)',
      '    kw_hits = metadata.find_blocked(" ".join(raw_kw), GUARDS)',
      '    out = {',
      '        "filename": row["filename"],',
      '        "clean_title": row["title"],',
      '        "title_chars": len(row["title"]),',
      '        "title_cap": COMPLIANCE["title_max_chars"],',
      '        "title_changed": row["title"] != raw_title,',
      '        "keywords": row["keywords"],',
      '        "keyword_count": len(row["keywords"]),',
      '        "keyword_cap": COMPLIANCE["keyword_max"],',
      '        "keyword_min": COMPLIANCE["keyword_min"],',
      '        "dupes_removed": len(raw_kw) - len(row["keywords"]),',
      '        "category": row["category"],',
      '        "warnings": row["warnings"],',
      '        "blocked": sorted(set(list(raw_hits) + list(kw_hits))),',
      '        "blocked_total": BLOCKED_TOTAL,',
      '    }',
      '    return json.dumps(out)',
      '',
      'def build_starter_csv(count=1, title="", keywords=""):',
      '    """Build a real Adobe CSV with the app\u2019s own csv_builder.write_csv.',
      '',
      '    Uses the shipped concept bank when the caller passes no title, so the',
      '    downloaded file is a genuine, ready-to-use starter CSV rather than a',
      '    hand-assembled imitation.',
      '    """',
      '    rows = []',
      '    if title.strip():',
      '        concept = {"id": "demo_concept", "title": title,',
      '                   "keywords": [k.strip() for k in keywords.split(",") if k.strip()],',
      '                   "category": 3}',
      '        rows.append(metadata.build_metadata(concept, 1, GUARDS,',
      '            title_max_chars=COMPLIANCE["title_max_chars"],',
      '            keyword_max=COMPLIANCE["keyword_max"],',
      '            filename_max_chars=COMPLIANCE["filename_max_chars"]))',
      '    else:',
      '        for concept in concepts.CONCEPTS[:max(1, int(count))]:',
      '            rows.append(metadata.build_metadata(concept, 1, GUARDS,',
      '                title_max_chars=COMPLIANCE["title_max_chars"],',
      '                keyword_max=COMPLIANCE["keyword_max"],',
      '                filename_max_chars=COMPLIANCE["filename_max_chars"]))',
      '    out_path = "/tmp/adobe_stock_upload.csv"',
      '    summary = csv_builder.write_csv(',
      '        rows, out_path,',
      '        max_rows=COMPLIANCE["csv_max_rows"],',
      '        max_bytes=COMPLIANCE["csv_max_bytes"],',
      '    )',
      '    first = summary["files"][0]',
      '    with open(first["path"], "rb") as fh:',
      '        payload = base64.b64encode(fh.read()).decode("ascii")',
      '    return json.dumps({',
      '        "filename": os.path.basename(first["path"]),',
      '        "b64": payload,',
      '        "rows": summary["total_rows"],',
      '        "bytes": first["bytes"],',
      '        "files": len(summary["files"]),',
      '    })',
      '',
      'def get_constants():',
      '    """The Adobe limits currently in force, for programmatic callers."""',
      '    return json.dumps({',
      '        "title_max_chars": COMPLIANCE["title_max_chars"],',
      '        "keyword_max": COMPLIANCE["keyword_max"],',
      '        "keyword_min": COMPLIANCE["keyword_min"],',
      '        "filename_max_chars": COMPLIANCE["filename_max_chars"],',
      '        "csv_max_rows": COMPLIANCE["csv_max_rows"],',
      '        "csv_max_bytes": COMPLIANCE["csv_max_bytes"],',
      '        "min_megapixels": COMPLIANCE["min_megapixels"],',
      '        "max_megapixels": COMPLIANCE["max_megapixels"],',
      '        "max_file_megabytes": COMPLIANCE["max_file_megabytes"],',
      '        "blocked_total": BLOCKED_TOTAL,',
      '        "concept_count": len(concepts.CONCEPTS),',
      '        "api_version": "1.0.0",',
      '    })',
    ].join('\n'));

    ready = true;
    btn.disabled = false;
    btn.textContent = 'Check compliance';
    var badBtn = document.getElementById('bad-example');
    if (badBtn) badBtn.disabled = false;
    var csvEnable = document.getElementById('download-csv');
    if (csvEnable) csvEnable.disabled = false;
    setStatus('Ready \u2014 running the app\u2019s own metadata.py', 'ok');
    apiResolve(window.AdobeStockChecker);
  }

  /* Build the result panel from what the real module returned. */
  function render(data) {
    var hardFail = data.blocked.length > 0;
    var kwShort = data.keyword_count < data.keyword_min;
    var pass = !hardFail && !kwShort;

    var html = '';

    html += '<div class="verdict ' + (pass ? 'pass' : 'fail') + '">' +
      (pass ? '\u2713 Adobe-compliant metadata' : '\u2717 Would be rejected or flagged') +
      '</div>';

    html += '<dl class="kv">';
    html += '<dt>Filename</dt><dd><code>' + esc(data.filename) + '</code></dd>';
    html += '<dt>Title</dt><dd>' + esc(data.clean_title) + '</dd>';
    html += '<dt>Title length</dt><dd>' + data.title_chars + ' / ' + data.title_cap +
      ' characters' + (data.title_changed ? ' <em>(rewritten to fit Adobe\u2019s rules)</em>' : '') + '</dd>';
    html += '<dt>Keywords</dt><dd>' + data.keyword_count + ' / ' + data.keyword_cap +
      (data.dupes_removed > 0 ? ' <em>(' + data.dupes_removed + ' duplicate or empty removed)</em>' : '') + '</dd>';
    html += '<dt>Category</dt><dd>' + data.category + '</dd>';
    html += '</dl>';

    if (data.keywords.length) {
      html += '<p style="margin:16px 0 6px;font-size:.85rem;color:#9aa4b2">Final keyword order (first 10 carry the most Adobe search weight):</p>';
      html += '<div>';
      data.keywords.forEach(function (k, i) {
        var strong = i < 10 ? ' style="border-color:#3d4553;color:#e6e9ef"' : '';
        html += '<span class="chip"' + strong + '>' + (i + 1) + '. ' + esc(k) + '</span>';
      });
      html += '</div>';
    }

    var issues = [];
    if (hardFail) {
      issues.push({ text: 'Blocked trademark / name terms found: ' + data.blocked.join(', '), cls: '' });
    }
    data.warnings.forEach(function (w) {
      issues.push({ text: w, cls: /blocked/i.test(w) ? '' : 'warn' });
    });

    if (issues.length) {
      html += '<ul class="issues">';
      issues.forEach(function (it) {
        html += '<li class="' + it.cls + '">' + esc(it.text) + '</li>';
      });
      html += '</ul>';
    }

    html += '<p style="margin:16px 0 0;font-size:.8rem;color:#9aa4b2">' +
      'Checked against all ' + data.blocked_total + ' blocked terms in <code>config.yaml</code> using ' +
      '<code>engine/metadata.py</code> running in WebAssembly.</p>';

    resultEl.innerHTML = html;
  }

  function check() {
    if (!ready) return;
    btn.disabled = true;
    btn.textContent = 'Checking...';

    try {
      var fn = pyodide.globals.get('check');
      var json = fn(titleEl.value, kwEl.value);
      fn.destroy();
      render(JSON.parse(json));
      setStatus('Checked with the app\u2019s live metadata.py', 'ok');
    } catch (err) {
      setStatus('Check failed: ' + (err && err.message ? err.message : String(err)), 'err');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Check compliance';
    }
  }

  /* Build a real Adobe CSV with the shipped writer and hand it to the browser. */
  function downloadCsv() {
    if (!ready) return;
    var dlBtn = document.getElementById('download-csv');
    if (dlBtn) { dlBtn.disabled = true; dlBtn.textContent = 'Building CSV...'; }

    try {
      var fn = pyodide.globals.get('build_starter_csv');
      var json = fn(6, titleEl.value, kwEl.value);
      fn.destroy();
      var data = JSON.parse(json);

      var bin = atob(data.b64);
      var bytes = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);

      var blob = new Blob([bytes], { type: 'text/csv;charset=utf-8' });
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = data.filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);

      setStatus('Downloaded ' + data.filename + ' \u2014 ' + data.rows + ' row(s), ' +
        data.bytes + ' bytes, written by the app\u2019s own csv_builder.py', 'ok');
    } catch (err) {
      setStatus('CSV build failed: ' + (err && err.message ? err.message : String(err)), 'err');
    } finally {
      if (dlBtn) { dlBtn.disabled = false; dlBtn.textContent = 'Download CSV'; }
    }
  }

  /* A deliberately bad example so the guards visibly fire. */
  function loadBadExample() {
    titleEl.value = 'MacBook on a desk inspired by Frank Gehry, with Coca Cola and a Nike shoe';
    kwEl.value = 'macbook, iphone, nike, starbucks, in the style of banksy, pikachu, lego, workspace';
    check();
  }

  btn.addEventListener('click', check);
  [titleEl, kwEl].forEach(function (el) {
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); check(); }
    });
  });

  var resetBtn = document.getElementById('bad-example');
  if (resetBtn) resetBtn.addEventListener('click', loadBadExample);

  var csvBtn = document.getElementById('download-csv');
  if (csvBtn) csvBtn.addEventListener('click', downloadCsv);

  boot().then(function () {
    check();
  }).catch(function (err) {
    var msg = err && err.message ? err.message : String(err);
    setStatus('Could not start the in-browser checker: ' + msg +
      ' \u2014 the app itself is unaffected.', 'err');
    btn.textContent = 'Checker unavailable';
    apiReject(new Error('AdobeStockChecker unavailable: ' + msg));
  });
})();
