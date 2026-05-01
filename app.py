import base64
import csv
import html
import json
import os
import re
import tempfile
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from src.multimodal_detector import MultimodalFakeNewsDetector


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "multimodal_model.json"
LATEST_NEWS_PATH = ROOT / "data" / "latest_news.csv"
HISTORICAL_NEWS_PATH = ROOT / "data" / "historical_news.csv"
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))


STYLE = """
:root {
  --ink: #101820;
  --muted: #687789;
  --line: rgba(145, 162, 180, .32);
  --paper: rgba(255, 255, 255, .72);
  --bg: #eef4f7;
  --accent: #0b74d1;
  --accent-dark: #074c8d;
  --cyan: #24c6dc;
  --mint: #22b28a;
  --good: #087443;
  --bad: #b42318;
  --warn: #b66a00;
  --shadow: 0 24px 70px rgba(25, 42, 58, .16);
  --soft-shadow: 0 14px 34px rgba(25, 42, 58, .10);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Arial, sans-serif;
  background: var(--bg);
  color: var(--ink);
  overflow-x: hidden;
}
body::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -2;
  background:
    radial-gradient(circle at 15% 8%, rgba(36, 198, 220, .22), transparent 30%),
    radial-gradient(circle at 86% 12%, rgba(11, 116, 209, .20), transparent 34%),
    linear-gradient(135deg, #f8fbfd 0%, #eaf2f6 44%, #f7fafb 100%);
}
body::after {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(16, 24, 32, .035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(16, 24, 32, .035) 1px, transparent 1px);
  background-size: 42px 42px;
  mask-image: linear-gradient(to bottom, rgba(0,0,0,.45), transparent 72%);
}
main { max-width: 1180px; margin: 0 auto; padding: 26px 18px 52px; }
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 0 22px;
  animation: rise-in .55s ease both;
}
.brand { display: flex; gap: 12px; align-items: center; }
.mark {
  width: 42px;
  height: 42px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: #fff;
  background:
    linear-gradient(145deg, rgba(255,255,255,.34), transparent 42%),
    linear-gradient(135deg, var(--accent), var(--cyan), #0f8f7f);
  font-weight: 800;
  box-shadow: 0 14px 30px rgba(11, 116, 209, .25), inset 0 1px 0 rgba(255,255,255,.48);
  position: relative;
  overflow: hidden;
}
.mark::after {
  content: "";
  position: absolute;
  top: 5px;
  left: 7px;
  right: 7px;
  height: 12px;
  border-radius: 999px;
  background: rgba(255,255,255,.42);
}
.brand h1 { margin: 0; font-size: 25px; letter-spacing: 0; }
.brand p { margin: 2px 0 0; color: var(--muted); }
.status-pill {
  border: 1px solid var(--line);
  background: rgba(255,255,255,.62);
  backdrop-filter: blur(18px) saturate(1.35);
  border-radius: 999px;
  padding: 8px 12px;
  color: var(--muted);
  font-size: 14px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.75);
}
.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(320px, .8fr);
  gap: 18px;
  align-items: stretch;
}
.panel {
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 18px;
  box-shadow: var(--soft-shadow), inset 0 1px 0 rgba(255,255,255,.72);
  backdrop-filter: blur(24px) saturate(1.25);
  transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease, background .22s ease;
  animation: rise-in .55s ease both;
}
.panel:hover {
  transform: translateY(-2px);
  border-color: rgba(11, 116, 209, .28);
  box-shadow: var(--shadow), inset 0 1px 0 rgba(255,255,255,.76);
}
.panel + .panel, .section { margin-top: 18px; }
.section-title { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 12px; }
h2, h3 { margin: 0; letter-spacing: 0; }
h2 { font-size: 20px; }
h3 { font-size: 16px; }
p { line-height: 1.55; }
label { display: block; font-weight: 700; margin: 14px 0 6px; }
textarea {
  width: 100%;
  min-height: 190px;
  resize: vertical;
  font: inherit;
  line-height: 1.5;
  padding: 13px;
  border: 1px solid #bdc7d1;
  border-radius: 8px;
  background: rgba(251,253,255,.84);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.8);
  transition: border-color .2s ease, box-shadow .2s ease, background .2s ease;
}
textarea:focus {
  outline: none;
  border-color: rgba(11, 116, 209, .68);
  background: #fff;
  box-shadow: 0 0 0 4px rgba(11, 116, 209, .12), inset 0 1px 0 rgba(255,255,255,.9);
}
input[type=file] { display: block; width: 100%; color: var(--muted); }
.actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
button {
  border: 0;
  background:
    linear-gradient(180deg, rgba(255,255,255,.30), rgba(255,255,255,0) 42%),
    linear-gradient(135deg, var(--accent), #0f8fdf);
  color: white;
  min-height: 42px;
  padding: 0 17px;
  border-radius: 8px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 0 12px 26px rgba(11, 116, 209, .28), inset 0 1px 0 rgba(255,255,255,.42);
  transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
}
button:hover { transform: translateY(-1px); filter: brightness(1.03); box-shadow: 0 16px 32px rgba(11, 116, 209, .34), inset 0 1px 0 rgba(255,255,255,.48); }
button:active { transform: translateY(0); }
.ghost {
  display: inline-flex;
  align-items: center;
  min-height: 42px;
  padding: 0 12px;
  border: 1px solid var(--line);
  border-radius: 8px;
  color: var(--muted);
  background: rgba(255,255,255,.70);
  text-decoration: none;
  font-weight: 700;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.72);
  transition: transform .18s ease, border-color .18s ease, color .18s ease;
}
.ghost:hover {
  transform: translateY(-1px);
  border-color: rgba(11, 116, 209, .35);
  color: var(--accent-dark);
}
.metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.metric {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 13px;
  background:
    linear-gradient(180deg, rgba(255,255,255,.80), rgba(255,255,255,.48));
  box-shadow: inset 0 1px 0 rgba(255,255,255,.76);
}
.metric strong { display: block; font-size: 24px; margin-bottom: 2px; }
.metric span, .muted { color: var(--muted); }
.result { display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); gap: 18px; }
.verdict-card {
  border-radius: 8px;
  padding: 18px;
  background:
    linear-gradient(180deg, rgba(255,255,255,.86), rgba(255,255,255,.54));
  border: 1px solid var(--line);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.76);
}
.score {
  font-size: 48px;
  font-weight: 900;
  margin: 6px 0;
  letter-spacing: 0;
  animation: soft-pop .42s ease both;
}
.confidence {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin: 6px 0 12px;
  padding: 8px 10px;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,.68);
  color: var(--muted);
  font-weight: 800;
  font-size: 14px;
}
.pulse {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: currentColor;
  box-shadow: 0 0 0 rgba(11, 116, 209, .24);
  animation: pulse 1.9s infinite;
}
.fake { color: var(--bad); }
.real { color: var(--good); }
.bar {
  height: 13px;
  border-radius: 999px;
  background: rgba(229,233,239,.90);
  overflow: hidden;
  box-shadow: inset 0 1px 3px rgba(16,24,32,.13);
}
.bar span {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, #ef6f61, var(--bad));
  box-shadow: 0 0 18px rgba(180,35,24,.30);
  animation: fill-in .8s cubic-bezier(.2,.8,.2,1) both;
}
.bar.realbar span { background: var(--good); }
.evidence-grid, .reference-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.chip-list { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.chip {
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 7px 10px;
  background: rgba(255,255,255,.72);
  font-size: 14px;
}
.refs { display: grid; gap: 10px; }
.ref {
  display: block;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 12px;
  background:
    linear-gradient(180deg, rgba(255,255,255,.84), rgba(255,255,255,.58));
  text-decoration: none;
  color: var(--ink);
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.70);
}
.ref:hover { transform: translateY(-2px); border-color: var(--accent); box-shadow: var(--soft-shadow), inset 0 1px 0 rgba(255,255,255,.78); }
.ref-title { font-weight: 800; margin-bottom: 5px; }
.ref-meta { color: var(--muted); font-size: 13px; }
.note {
  border-left: 4px solid var(--warn);
  background: #fff8ed;
  padding: 11px 12px;
  border-radius: 6px;
  color: #5d3a00;
}
ul { padding-left: 20px; }
li { margin: 7px 0; }
img.preview { max-width: 100%; border-radius: 8px; border: 1px solid var(--line); }
.empty-preview {
  min-height: 220px;
  border: 1px dashed #b9c7d4;
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: var(--muted);
  background: rgba(247,250,252,.64);
  text-align: center;
  padding: 18px;
}
.glass-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-top: 14px;
}
.strip-item {
  padding: 12px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(255,255,255,.78), rgba(255,255,255,.46));
}
.strip-item strong { display: block; font-size: 18px; }
.panel:nth-of-type(2) { animation-delay: .05s; }
.section { animation-delay: .08s; }
@keyframes rise-in {
  from { opacity: 0; transform: translateY(12px) scale(.992); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes soft-pop {
  from { opacity: 0; transform: translateY(6px) scale(.96); filter: blur(2px); }
  to { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
}
@keyframes fill-in {
  from { transform: scaleX(0); transform-origin: left; }
  to { transform: scaleX(1); transform-origin: left; }
}
@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(11, 116, 209, .24); }
  70% { box-shadow: 0 0 0 9px rgba(11, 116, 209, 0); }
  100% { box-shadow: 0 0 0 0 rgba(11, 116, 209, 0); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .001ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
    transition-duration: .001ms !important;
  }
}
@media (max-width: 860px) {
  .hero, .result, .evidence-grid, .reference-grid { grid-template-columns: 1fr; }
  .metrics { grid-template-columns: 1fr; }
  .glass-strip { grid-template-columns: 1fr; }
  .topbar { align-items: flex-start; flex-direction: column; }
}
"""


STOPWORDS = {
    "about", "after", "again", "against", "also", "and", "are", "because", "been", "before",
    "being", "between", "but", "can", "could", "from", "has", "have", "into", "its", "more",
    "new", "news", "not", "over", "said", "says", "than", "that", "the", "their", "then",
    "there", "they", "this", "through", "under", "was", "were", "with", "would", "you",
}


def ensure_model() -> MultimodalFakeNewsDetector:
    if not MODEL_PATH.exists():
        raise RuntimeError("Model not found. Run make_sample_data.py and train.py first.")
    return MultimodalFakeNewsDetector.load(MODEL_PATH)


MODEL = ensure_model()


def tokenize_reference(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z']+", text.lower())
    return [token for token in tokens if len(token) > 2 and token not in STOPWORDS]


def load_reference_rows() -> list[dict]:
    rows = []
    for path in [LATEST_NEWS_PATH, HISTORICAL_NEWS_PATH]:
        if not path.exists():
            continue
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row.get("url") and row.get("title"):
                    rows.append(row)
    return rows


def find_real_references(text: str, limit: int = 5) -> list[dict]:
    query_tokens = Counter(tokenize_reference(text))
    if not query_tokens:
        return []

    query_set = set(query_tokens)
    matches = []
    seen_urls = set()
    for row in load_reference_rows():
        url = row.get("url", "")
        if url in seen_urls:
            continue
        seen_urls.add(url)
        haystack = f"{row.get('title', '')} {row.get('summary', '')}"
        candidate_tokens = set(tokenize_reference(haystack))
        if not candidate_tokens:
            continue
        overlap = query_set & candidate_tokens
        if not overlap:
            continue

        fake_probability = float(row.get("fake_probability") or 0.5)
        credibility_bonus = max(0.0, 0.75 - fake_probability)
        score = (len(overlap) / max(len(query_set), 1)) + credibility_bonus
        enriched = dict(row)
        enriched["match_score"] = score
        enriched["shared_terms"] = ", ".join(sorted(overlap)[:8])
        matches.append((score, len(overlap), fake_probability, enriched))

    matches.sort(key=lambda item: (item[0], item[1], -item[2]), reverse=True)
    return [row for _, _, _, row in matches[:limit]]


def news_stats() -> dict:
    latest = 0
    historical = 0
    if LATEST_NEWS_PATH.exists():
        with LATEST_NEWS_PATH.open(newline="", encoding="utf-8") as handle:
            latest = sum(1 for _ in csv.DictReader(handle))
    if HISTORICAL_NEWS_PATH.exists():
        with HISTORICAL_NEWS_PATH.open(newline="", encoding="utf-8") as handle:
            historical = sum(1 for _ in csv.DictReader(handle))
    return {"latest": latest, "historical": historical, "total": latest + historical}


def page(content: str) -> bytes:
    stats = news_stats()
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Explainable Fake News Detector</title>
  <style>{STYLE}</style>
</head>
<body>
  <main>
    <header class="topbar">
      <div class="brand">
        <div class="mark">AI</div>
        <div>
          <h1>Explainable Fake News Detector</h1>
          <p>Multimodal detection with live publisher references</p>
        </div>
      </div>
      <div class="status-pill">{stats["total"]} reference articles indexed</div>
    </header>
    {content}
  </main>
</body>
</html>""".encode("utf-8")


def form(result_html: str = "") -> bytes:
    example = "Shocking secret cure doctors do not want you to know goes viral online"
    stats = news_stats()
    content = f"""
    <section class="hero">
      <div class="panel">
        <div class="section-title">
          <h2>Analyze a News Claim</h2>
          <span class="muted">Text + optional image</span>
        </div>
        <form method="post" enctype="multipart/form-data">
          <label for="text">News text</label>
          <textarea id="text" name="text" placeholder="{html.escape(example)}"></textarea>
          <label for="image">Optional image</label>
          <input id="image" type="file" name="image" accept="image/*">
          <div class="actions">
            <button type="submit">Analyze News</button>
            <a class="ghost" href="/">Clear</a>
          </div>
        </form>
      </div>
      <aside class="panel">
        <div class="section-title">
          <h2>Reference Library</h2>
        </div>
        <div class="metrics">
          <div class="metric"><strong>{stats["latest"]}</strong><span>latest rows</span></div>
          <div class="metric"><strong>{stats["historical"]}</strong><span>history rows</span></div>
          <div class="metric"><strong>220</strong><span>publisher domains</span></div>
        </div>
        <p class="muted">The detector is calibrated with collected publisher articles, so normal hard-news wording is not automatically treated as fake.</p>
        <div class="note">Use the result as a research signal, not as a final fact-check verdict. Open the reference links and compare the claim.</div>
      </aside>
    </section>
    {result_html}
    """
    return page(content)


def render_result(text: str, image_path: str | None, image_bytes: bytes | None) -> str:
    prediction = MODEL.predict(text, image_path)
    fake_pct = prediction["probability_fake"] * 100
    real_pct = prediction["probability_real"] * 100
    confidence_pct = max(prediction["probability_fake"], prediction["probability_real"]) * 100
    if confidence_pct >= 85:
        confidence_label = "High confidence"
    elif confidence_pct >= 65:
        confidence_label = "Medium confidence"
    else:
        confidence_label = "Needs human review"
    label_class = "fake" if prediction["label"] == "fake" else "real"
    label_text = prediction["label"].upper()

    fake_items = "".join(
        f"<li>{html.escape(item['feature'])}: +{item['impact']:.3f}</li>"
        for item in prediction["explanation"]["fake_evidence"]
    ) or "<li>No strong fake evidence found.</li>"
    real_items = "".join(
        f"<li>{html.escape(item['feature'])}: {item['impact']:.3f}</li>"
        for item in prediction["explanation"]["real_evidence"]
    ) or "<li>No strong real evidence found.</li>"

    preview = ""
    if image_bytes:
        encoded = base64.b64encode(image_bytes).decode("ascii")
        preview = f'<img class="preview" src="data:image/png;base64,{encoded}" alt="Uploaded preview">'
    else:
        preview = '<div class="empty-preview">No image uploaded<br><span class="muted">The model used neutral image features.</span></div>'

    references_html = ""
    if prediction["label"] == "fake":
        refs = find_real_references(text)
        if refs:
            ref_cards = "".join(
                f"""
                <a class="ref" href="{html.escape(row.get('url', ''))}" target="_blank" rel="noopener">
                  <div class="ref-title">{html.escape(row.get('title', 'Untitled'))}</div>
                  <div class="ref-meta">{html.escape(row.get('source', 'Unknown source'))} · {html.escape(row.get('published_at', ''))}</div>
                  <div class="ref-meta">Match terms: {html.escape(row.get('shared_terms', ''))}</div>
                </a>
                """
                for row in refs
            )
            references_html = f"""
            <section class="panel section">
              <div class="section-title">
                <h2>Related Real-News References</h2>
                <span class="muted">Best matches from collected publishers</span>
              </div>
              <div class="refs">{ref_cards}</div>
            </section>
            """
        else:
            search_url = "https://news.google.com/search?q=" + html.escape(text.replace(" ", "+"))
            references_html = f"""
            <section class="panel section">
              <div class="section-title">
                <h2>Related Real-News References</h2>
              </div>
              <p class="muted">No close match was found in the local reference library yet.</p>
              <a class="ghost" href="{search_url}" target="_blank" rel="noopener">Search Google News</a>
            </section>
            """

    return f"""
    <section class="panel section result">
      <div class="verdict-card">
        <p class="muted">Prediction</p>
        <div class="score {label_class}">{label_text}</div>
        <div class="confidence {label_class}"><span class="pulse"></span>{confidence_label}</div>
        <p>Fake probability: <strong>{fake_pct:.1f}%</strong></p>
        <div class="bar {'realbar' if prediction["label"] == "real" else ''}"><span style="width: {fake_pct:.1f}%"></span></div>
        <div class="glass-strip">
          <div class="strip-item"><strong>{fake_pct:.1f}%</strong><span class="muted">fake score</span></div>
          <div class="strip-item"><strong>{real_pct:.1f}%</strong><span class="muted">real score</span></div>
          <div class="strip-item"><strong>{confidence_pct:.1f}%</strong><span class="muted">confidence</span></div>
        </div>
        <p class="muted">Text analyzed:</p>
        <p>{html.escape(text)}</p>
      </div>
      <div>{preview}</div>
    </section>
    {references_html}
    <section class="panel section">
      <div class="section-title">
        <h2>Model Explanation</h2>
        <span class="muted">Top feature contributions</span>
      </div>
      <div class="evidence-grid">
      <div>
        <h3>Evidence Toward Fake</h3>
        <ul>{fake_items}</ul>
      </div>
      <div>
        <h3>Evidence Toward Real</h3>
        <ul>{real_items}</ul>
      </div>
      </div>
    </section>
    """


def parse_multipart(body: bytes, content_type: str) -> dict:
    boundary = content_type.split("boundary=")[-1].encode()
    fields = {}
    for part in body.split(b"--" + boundary):
        if b"Content-Disposition" not in part:
            continue
        header, _, value = part.partition(b"\r\n\r\n")
        value = value.rstrip(b"\r\n")
        header_text = header.decode("utf-8", errors="ignore")
        name = header_text.split('name="')[1].split('"')[0]
        filename = None
        if 'filename="' in header_text:
            filename = header_text.split('filename="')[1].split('"')[0]
        fields[name] = {"filename": filename, "value": value}
    return fields


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.respond(form())

    def do_POST(self) -> None:
        content_length = int(self.headers.get("Content-Length", "0"))
        content_type = self.headers.get("Content-Type", "")
        body = self.rfile.read(content_length)

        image_path = None
        image_bytes = None
        if "multipart/form-data" in content_type:
            fields = parse_multipart(body, content_type)
            text = fields.get("text", {}).get("value", b"").decode("utf-8", errors="ignore").strip()
            image_field = fields.get("image")
            if image_field and image_field.get("filename") and image_field.get("value"):
                image_bytes = image_field["value"]
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
                tmp.write(image_bytes)
                tmp.close()
                image_path = tmp.name
        else:
            parsed = parse_qs(body.decode("utf-8", errors="ignore"))
            text = parsed.get("text", [""])[0].strip()

        if not text:
            result_html = '<section class="panel"><p class="fake">Please enter news text first.</p></section>'
        else:
            result_html = render_result(text, image_path, image_bytes)
        self.respond(form(result_html))

    def respond(self, body: bytes) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"App running at http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
