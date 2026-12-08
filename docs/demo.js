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
      'import sys, json, yaml',
      'sys.path.insert(0, "/app/engine")',
      'import metadata',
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
    ].join('\n'));

    ready = true;
    btn.disabled = false;
    btn.textContent = 'Check compliance';
    var badBtn = document.getElementById('bad-example');
    if (badBtn) badBtn.disabled = false;
    setStatus('Ready \u2014 running the app\u2019s own metadata.py', 'ok');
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

  boot().then(function () {
    check();
  }).catch(function (err) {
    setStatus('Could not start the in-browser checker: ' + (err && err.message ? err.message : String(err)) +
      ' \u2014 the app itself is unaffected.', 'err');
    btn.textContent = 'Checker unavailable';
  });
})();
