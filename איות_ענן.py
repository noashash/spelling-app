"""
בדיקת איות — נועה ששר
גרסת ענן — היסטוריה נשמרת בדפדפן של כל משתמש
"""

import http.server
import json
import socketserver
import threading
import re
import os
from urllib.parse import urlparse, parse_qs, quote
from urllib.request import urlopen, Request
from urllib.error import URLError

HTML = """<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>בדיקת איות</title>
<link rel="apple-touch-icon" href="/icon.png">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#4a7c59">
<style>
  * { box-sizing: border-box; }
  body {
    font-family: Arial, sans-serif;
    background: #f5f0e8;
    margin: 0 auto;
    max-width: 720px;
    padding: 24px 16px;
  }
  h1 { color: #2c2c2c; font-size: 1.6em; margin-bottom: 4px; }
  .sub { color: #888; font-size: 0.88em; margin-bottom: 24px; }
  label { font-weight: bold; display: block; margin-bottom: 5px; }
  .hint { color: #999; font-size: 0.83em; margin-bottom: 10px; }
  .search-row { display: flex; flex-direction: row-reverse; gap: 8px; margin-bottom: 22px; }
  input[type=text] {
    flex: 1; font-size: 1.1em; padding: 8px 12px;
    border: 1px solid #ccc; border-radius: 6px; direction: rtl;
  }
  button.main-btn {
    background: #4a7c59; color: white; border: none;
    padding: 8px 22px; font-size: 1.1em; border-radius: 6px;
    cursor: pointer; white-space: nowrap;
  }
  button.main-btn:hover { background: #3a6347; }

  .tabs { display: flex; gap: 4px; margin-bottom: 20px; }
  .tab {
    padding: 7px 18px; border-radius: 6px 6px 0 0;
    border: 1px solid #ccc; border-bottom: none;
    background: #e8e3db; cursor: pointer; font-size: 0.95em; color: #555;
  }
  .tab.active { background: white; color: #2c2c2c; font-weight: bold; }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; }

  .verdict {
    font-size: 1.05em; font-weight: bold; color: #2c6e2c;
    margin-bottom: 18px; padding: 10px 14px;
    background: #edf7ed; border-radius: 6px; border-right: 4px solid #4a7c59;
  }
  .verdict .word { font-size: 1.2em; }
  .source-tag {
    display: inline-block; background: #d4ecd4; color: #3a6347;
    font-size: 0.78em; padding: 2px 8px; border-radius: 10px; margin-right: 6px;
  }
  .no-verdict {
    color: #7a5000; background: #fff8ee;
    border-right: 4px solid #e0a040;
    padding: 10px 14px; border-radius: 6px; margin-bottom: 18px; font-size: 0.95em;
  }
  .variant-block {
    margin-bottom: 16px; border: 1px solid #e0ddd6;
    border-radius: 8px; overflow: hidden; background: white;
  }
  .variant-header {
    display: flex; justify-content: space-between; align-items: center;
    padding: 9px 14px; background: #f7f4ef; border-bottom: 1px solid #e8e4dc;
    flex-wrap: wrap; gap: 6px;
  }
  .variant-header.has-results { background: #edf7ed; }
  .variant-word { font-weight: bold; font-size: 1.05em; }
  .badges { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  .badge {
    font-size: 0.78em; padding: 2px 9px; border-radius: 10px;
    text-decoration: none; white-space: nowrap;
  }
  .badge-wiki { background: #e8f0fb; color: #2a5db0; }
  .badge-wikt { background: #f0e8fb; color: #6a2ab0; }
  .badge-academy {
    background: #4a7c59; color: white; cursor: pointer;
    border: none; font-size: 0.78em; padding: 2px 9px; border-radius: 10px;
  }
  .badge-academy:hover { background: #3a6347; }
  .badge-none { background: #eee; color: #999; }
  .snippets { padding: 10px 14px; }
  .snippet-item {
    font-size: 0.87em; color: #444; margin-bottom: 8px;
    padding-bottom: 8px; border-bottom: 1px solid #f0ede8; line-height: 1.6;
  }
  .snippet-item:last-child { border-bottom: none; margin-bottom: 0; padding-bottom: 0; }
  .snippet-source { font-size: 0.82em; color: #888; margin-bottom: 2px; }
  mark { background: #fff3b0; border-radius: 2px; padding: 0 2px; }

  .manual-save {
    margin-top: 18px; padding: 12px 14px;
    background: #fdfaf5; border: 1px solid #e0ddd6; border-radius: 8px;
  }
  .manual-save label { font-size: 0.9em; color: #555; margin-bottom: 8px; }
  .manual-options { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px; }
  .manual-options button {
    background: white; color: #2c2c2c; border: 1px solid #ccc;
    padding: 5px 14px; border-radius: 20px; font-size: 0.95em; cursor: pointer;
  }
  .manual-options button.selected { background: #4a7c59; color: white; border-color: #4a7c59; }
  .save-btn {
    background: #4a7c59; color: white; border: none;
    padding: 6px 18px; border-radius: 6px; font-size: 0.9em; cursor: pointer;
  }
  .save-btn:disabled { background: #aaa; cursor: default; }
  .save-btn:hover:not(:disabled) { background: #3a6347; }
  .saved-msg { color: #2c6e2c; font-size: 0.88em; margin-top: 6px; }

  .history-table { width: 100%; border-collapse: collapse; font-size: 0.9em; }
  .history-table th {
    background: #4a7c59; color: white; padding: 8px 10px;
    text-align: right; font-weight: normal;
  }
  .history-table td { padding: 8px 10px; border-bottom: 1px solid #eee; vertical-align: top; }
  .history-table tr:hover td { background: #f9f6f0; }
  .correct-word { color: #2c6e2c; font-weight: bold; }
  .variants-list { color: #888; font-size: 0.85em; }
  .del-btn {
    background: none; border: none; color: #ccc;
    cursor: pointer; font-size: 1em; padding: 0 4px;
  }
  .del-btn:hover { color: #c0392b; }
  .no-history { color: #aaa; text-align: center; padding: 30px; }
  .empty { color: #aaa; font-size: 0.95em; }
  .searching { color: #888; font-style: italic; }
</style>
</head>
<body>
<h1>בדיקת איות</h1>
<p class="sub">ויקיפדיה &bull; ויקימילון &bull; קישור ישיר לאקדמיה ללשון העברית</p>

<div class="tabs">
  <div class="tab active" onclick="showTab('search')">בדיקת איות</div>
  <div class="tab" onclick="showTab('history'); renderHistory()">מאגר מילים</div>
</div>

<div id="tab-search" class="tab-panel active">
  <label>הכניסי את גרסאות האיות לבדיקה:</label>
  <p class="hint">הפרדי בין הגרסאות בפסיק &nbsp;|&nbsp; לדוגמה: להיפגש, להפגש</p>
  <div class="search-row">
    <input type="text" id="word" placeholder="גרסה א, גרסה ב, גרסה ג..." autofocus>
    <button class="main-btn" onclick="search()">בדוק</button>
  </div>
  <div id="results"><span class="empty">הכניסי גרסאות ולחצי Enter</span></div>
</div>

<div id="tab-history" class="tab-panel">
  <div id="history-content"></div>
</div>

<script>
// ── היסטוריה ב-localStorage ──
function getHistory() {
  try { return JSON.parse(localStorage.getItem('spelling_history') || '[]'); }
  catch(e) { return []; }
}
function setHistory(h) {
  localStorage.setItem('spelling_history', JSON.stringify(h));
}
function saveToHistory(variants, correct) {
  var h = getHistory();
  var varSet = variants.slice().sort().join(',');
  var found = false;
  for (var i = 0; i < h.length; i++) {
    if (h[i].variants.slice().sort().join(',') === varSet) {
      h[i].correct = correct;
      h[i].date = new Date().toISOString().slice(0,10);
      found = true; break;
    }
  }
  if (!found) h.push({ variants: variants, correct: correct, date: new Date().toISOString().slice(0,10) });
  h.sort(function(a,b){ return (a.correct||'').localeCompare(b.correct||'','he'); });
  setHistory(h);
}
function lookupHistory(variants) {
  var h = getHistory();
  var varSet = variants.slice().sort().join(',');
  for (var i = 0; i < h.length; i++) {
    if (h[i].variants.slice().sort().join(',') === varSet) return h[i].correct;
    for (var j = 0; j < variants.length; j++) {
      if (h[i].variants.indexOf(variants[j]) !== -1 && h[i].correct) return h[i].correct;
    }
  }
  return null;
}

// ── כרטיסיות ──
function showTab(name) {
  document.querySelectorAll('.tab').forEach(function(t,i){
    t.classList.toggle('active', (i===0)===(name==='search'));
  });
  document.getElementById('tab-search').classList.toggle('active', name==='search');
  document.getElementById('tab-history').classList.toggle('active', name==='history');
}

// ── חיפוש ──
document.getElementById('word').addEventListener('keydown', function(e){
  if (e.key === 'Enter') search();
});

document.addEventListener('click', function(e) {
  var acad = e.target.closest('.badge-academy');
  if (acad) { window.open(acad.dataset.url, '_blank'); return; }
  var opt = e.target.closest('.manual-options button');
  if (opt) {
    selectedCorrect = opt.dataset.word;
    opt.closest('.manual-options').querySelectorAll('button').forEach(function(b){ b.classList.remove('selected'); });
    opt.classList.add('selected');
    var sb = opt.closest('.manual-save').querySelector('.save-btn');
    if (sb) sb.disabled = false;
  }
});

var selectedCorrect = null;
var currentVariants = [];

function search() {
  var val = document.getElementById('word').value.trim();
  if (!val) return;
  var variants = val.split(',').map(function(v){ return v.trim(); }).filter(Boolean);

  // בדיקה במאגר קודם
  var cached = lookupHistory(variants);
  if (cached) {
    var html = '<div class="verdict">✓ הצורה הנכונה: <span class="word">' + cached + '</span> <span class="source-tag">מהמאגר שלך</span></div>';
    html += buildManualSave(variants, cached);
    document.getElementById('results').innerHTML = html;
    return;
  }

  document.getElementById('results').innerHTML = '<span class="searching">מחפש... (עשוי לקחת כמה שניות)</span>';
  fetch('/search?q=' + encodeURIComponent(val))
    .then(function(r){ return r.json(); })
    .then(function(data){
      if (data.correct) saveToHistory(variants, data.correct);
      render(data, variants);
    })
    .catch(function(){
      document.getElementById('results').innerHTML = '<span style="color:red">שגיאה. בדקי שיש חיבור לאינטרנט.</span>';
    });
}

function hl(text, word) {
  if (!word || !text) return text || '';
  return text.split(word).join('<mark>' + word + '</mark>');
}
function stripHtml(s) { return s ? s.replace(/<[^>]+>/g,'') : ''; }

function render(data, variants) {
  var html = '';
  if (data.correct) {
    html += '<div class="verdict">✓ הצורה הנכונה לפי ויקיפדיה: <span class="word">' + data.correct + '</span>';
    if (data.correct_hits) html += ' <span class="source-tag">' + data.correct_hits.toLocaleString() + ' תוצאות</span>';
    html += '<br><small style="font-weight:normal;color:#555">לאימות דקדוקי — לחצי "פתח באקדמיה"</small></div>';
  } else {
    html += '<div class="no-verdict">⚠ לא נמצאה הכרעה ברורה — השתמשי בכפתורי "פתח באקדמיה" למטה</div>';
  }

  data.variants.forEach(function(v) {
    var hasR = v.wiki_hits > 0;
    html += '<div class="variant-block"><div class="variant-header ' + (hasR?'has-results':'') + '">';
    html += '<span class="variant-word">' + v.word + '</span><div class="badges">';
    html += hasR ? '<span class="badge badge-wiki">ויקיפדיה: ' + v.wiki_hits.toLocaleString() + '</span>'
                 : '<span class="badge badge-none">ויקיפדיה: 0</span>';
    html += '<a class="badge badge-wikt" href="' + v.wikt_url + '" target="_blank">ויקימילון ←</a>';
    html += '<button class="badge badge-academy" data-url="' + v.academy_url + '">פתח באקדמיה ←</button>';
    html += '</div></div>';
    if (v.snippets && v.snippets.length) {
      html += '<div class="snippets">';
      v.snippets.forEach(function(s){
        html += '<div class="snippet-item"><div class="snippet-source">' + s.title + '</div>';
        html += hl(stripHtml(s.snippet), v.word) + '</div>';
      });
      html += '</div>';
    }
    html += '</div>';
  });

  html += buildManualSave(variants || data.variants.map(function(v){return v.word;}), data.correct);
  document.getElementById('results').innerHTML = html;
}

function buildManualSave(words, autoCorrect) {
  currentVariants = words;
  selectedCorrect = autoCorrect || null;
  var html = '<div class="manual-save"><label>שמרי למאגר — בחרי את הצורה הנכונה:</label>';
  html += '<div class="manual-options">';
  words.forEach(function(w){
    var sel = (w === autoCorrect) ? ' selected' : '';
    html += '<button class="' + sel + '" data-word="' + w + '">' + w + '</button>';
  });
  html += '</div>';
  html += '<button class="save-btn" id="save-btn" ' + (selectedCorrect?'':'disabled') + ' onclick="saveManual()">שמור למאגר</button>';
  html += '<div class="saved-msg" id="saved-msg"></div></div>';
  return html;
}

function saveManual() {
  if (!selectedCorrect) return;
  saveToHistory(currentVariants, selectedCorrect);
  document.getElementById('saved-msg').textContent = 'נשמר בהצלחה למאגר';
  document.getElementById('save-btn').disabled = true;
}

// ── מאגר ──
function renderHistory() {
  var h = getHistory();
  var el = document.getElementById('history-content');
  if (!h.length) {
    el.innerHTML = '<p class="no-history">המאגר ריק — חיפושים יישמרו כאן אוטומטית</p>';
    return;
  }
  var html = '<table class="history-table"><tr><th>הצורה הנכונה</th><th>גרסאות שנבדקו</th><th>תאריך</th><th></th></tr>';
  h.forEach(function(row, i){
    html += '<tr><td class="correct-word">' + (row.correct||'—') + '</td>';
    html += '<td class="variants-list">' + row.variants.join(' / ') + '</td>';
    html += '<td>' + (row.date||'') + '</td>';
    html += '<td><button class="del-btn" data-idx="' + i + '" onclick="deleteEntry(this)">✕</button></td></tr>';
  });
  html += '</table>';
  el.innerHTML = html;
}

function deleteEntry(btn) {
  var i = parseInt(btn.dataset.idx);
  var h = getHistory();
  h.splice(i, 1);
  setHistory(h);
  renderHistory();
}
</script>
</body>
</html>
"""


def fetch_url(url):
    try:
        req = Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
            "Accept-Language": "he,en;q=0.9"
        })
        with urlopen(req, timeout=10) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception:
        return ""


def wiki_search(word):
    url = (
        f"https://he.wikipedia.org/w/api.php?action=query&list=search"
        f"&srsearch={quote(word)}&format=json&srlimit=3&srprop=snippet"
    )
    raw = fetch_url(url)
    if not raw:
        return 0, []
    try:
        data = json.loads(raw)
        total = data["query"]["searchinfo"]["totalhits"]
        snippets = [{"title": r["title"], "snippet": r.get("snippet", "")}
                    for r in data["query"]["search"]]
        return total, snippets
    except Exception:
        return 0, []


def wikt_lookup(word):
    url = (
        f"https://he.wiktionary.org/w/api.php?action=query&titles={quote(word)}"
        f"&prop=extracts&exintro=1&exsentences=3&format=json"
    )
    raw = fetch_url(url)
    if not raw:
        return None
    try:
        data = json.loads(raw)
        for pid, page in data["query"]["pages"].items():
            if pid != "-1" and "extract" in page:
                extract = re.sub(r'<[^>]+>', '', page["extract"]).strip()
                extract = re.sub(r'\s+', ' ', extract)
                if extract:
                    return {"title": page["title"], "extract": extract[:300]}
    except Exception:
        pass
    return None


def decide(variants):
    results = []
    best_word, best_hits = None, 0

    for word in variants:
        hits, snippets = wiki_search(word)
        results.append({
            "word": word,
            "wiki_hits": hits,
            "snippets": snippets,
            "wikt_url": f"https://he.wiktionary.org/wiki/{quote(word)}",
            "academy_url": f"https://hebrew-academy.org.il/?s={quote(word)}"
        })
        if hits > best_hits:
            best_hits, best_word = hits, word

    wikt = None
    for v in results:
        wikt = wikt_lookup(v["word"])
        if wikt:
            break

    correct, correct_hits = None, None
    if best_word and len(variants) > 1:
        others_max = max((v["wiki_hits"] for v in results if v["word"] != best_word), default=0)
        if best_hits > 0 and (others_max == 0 or best_hits / max(others_max, 1) >= 3):
            correct, correct_hits = best_word, best_hits

    return correct, correct_hits, results, wikt


class ThreadingServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))

        elif parsed.path == "/search":
            params = parse_qs(parsed.query)
            raw = params.get("q", [""])[0]
            variants = [v.strip() for v in raw.split(",") if v.strip()]
            if not variants:
                result = {"correct": None, "correct_hits": None, "variants": [], "wiktionary": None}
            else:
                correct, correct_hits, variants_detail, wikt = decide(variants)
                result = {"correct": correct, "correct_hits": correct_hits,
                          "variants": variants_detail, "wiktionary": wikt}
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

        elif parsed.path == "/manifest.json":
            manifest = {
                "name": "בדיקת איות",
                "short_name": "איות",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#f5f0e8",
                "theme_color": "#4a7c59",
                "icons": [{"src": "/icon.png", "sizes": "192x192", "type": "image/png"}]
            }
            body = json.dumps(manifest, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/manifest+json")
            self.end_headers()
            self.wfile.write(body)

        elif parsed.path == "/icon.png":
            # אייקון SVG המומר ל-PNG דרך canvas — מוגש כ-SVG עם content-type image/svg+xml
            svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" viewBox="0 0 192 192">
  <rect width="192" height="192" rx="40" fill="#4a7c59"/>
  <text x="96" y="140" font-family="Arial, sans-serif" font-size="120" font-weight="bold"
        fill="white" text-anchor="middle">א</text>
</svg>'''
            body = svg.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml")
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", 5555))
    import webbrowser
    with ThreadingServer(("0.0.0.0", PORT), Handler) as httpd:
        print(f"האפליקציה פועלת בכתובת: http://localhost:{PORT}")
        print("לסגירה: לחצי Ctrl+C")
        if PORT == 5555:
            threading.Timer(0.5, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
        httpd.serve_forever()
