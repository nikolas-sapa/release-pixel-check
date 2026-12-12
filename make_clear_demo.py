#!/usr/bin/env python3
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
DEMO = ROOT / "demo"
HTML_DIR = DEMO / "clear-html"
FRAME_DIR = DEMO / "clear-frames"
HTML_DIR.mkdir(parents=True, exist_ok=True)
FRAME_DIR.mkdir(parents=True, exist_ok=True)

CSS = """
:root {
  --bg: #070b12;
  --panel: #0e1624;
  --panel2: #111c2d;
  --line: #263852;
  --text: #f4f7fb;
  --muted: #93a4ba;
  --accent: #006bff;
  --red: #ff4d5e;
  --green: #37d99a;
}
* { box-sizing: border-box; }
html, body { margin: 0; width: 1280px; height: 720px; overflow: hidden; }
body {
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
  background:
    radial-gradient(circle at 85% 15%, rgba(0,107,255,.24), transparent 30%),
    linear-gradient(135deg, #070b12 0%, #0a1220 100%);
}
.slide { width: 1280px; height: 720px; padding: 42px 52px; position: relative; }
.eyebrow {
  color: #7fb4ff;
  font-family: Menlo, monospace;
  font-size: 17px;
  letter-spacing: 1.8px;
  text-transform: uppercase;
  margin-bottom: 12px;
}
h1 { margin: 0 0 24px; font-size: 54px; line-height: 1.02; letter-spacing: -1.8px; }
h2 { margin: 0; font-size: 40px; line-height: 1.08; letter-spacing: -1px; }
p { margin: 0; }
.grid { display: grid; grid-template-columns: 1.03fr .97fr; gap: 34px; align-items: stretch; }
.card {
  background: rgba(14,22,36,.92);
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 22px;
  box-shadow: 0 20px 50px rgba(0,0,0,.28);
}
.input-shot {
  background: white;
  border-radius: 16px;
  height: 158px;
  overflow: hidden;
  border: 1px solid rgba(255,255,255,.35);
}
.input-shot img {
  width: 100%;
  height: 158px;
  object-fit: cover;
  object-position: left top;
  display: block;
}
.caption { color: var(--muted); font-size: 22px; margin-top: 16px; line-height: 1.3; }
.caption strong { color: var(--text); }
.rows { display: flex; flex-direction: column; gap: 16px; }
.row {
  display: grid;
  grid-template-columns: 205px 1fr;
  gap: 14px;
  align-items: center;
  background: var(--panel2);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 16px 18px;
  min-height: 78px;
}
.label { color: var(--muted); font-size: 18px; line-height: 1.2; }
.value { font-family: Menlo, monospace; font-size: 28px; font-weight: 700; }
.value.red { color: var(--red); }
.value.blue { color: #78b4ff; }
.value.green { color: var(--green); }
.tag {
  display: inline-block;
  vertical-align: middle;
  margin-left: 12px;
  padding: 5px 9px;
  border-radius: 999px;
  font-family: Menlo, monospace;
  font-size: 13px;
  letter-spacing: .8px;
}
.tag.red { color: white; background: rgba(255,77,94,.22); border: 1px solid rgba(255,77,94,.55); }
.tag.blue { color: white; background: rgba(0,107,255,.25); border: 1px solid rgba(0,107,255,.65); }
.tag.green { color: #06130d; background: var(--green); }
.verdict {
  position: absolute;
  left: 52px;
  right: 52px;
  bottom: 62px;
  border-radius: 22px;
  padding: 20px 26px;
  font-size: 42px;
  font-weight: 800;
  letter-spacing: -1px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.verdict.red { background: rgba(255,77,94,.15); border: 2px solid rgba(255,77,94,.72); color: var(--red); }
.verdict.green { background: rgba(55,217,154,.13); border: 2px solid rgba(55,217,154,.68); color: var(--green); }
.verdict.blue { background: rgba(0,107,255,.15); border: 2px solid rgba(0,107,255,.72); color: #78b4ff; }
.verdict small { font-family: Menlo, monospace; font-size: 18px; color: var(--text); font-weight: 500; }
.explain {
  margin-top: 26px;
  color: #c9d7e9;
  font-size: 26px;
  line-height: 1.35;
}
.explain strong { color: #78b4ff; }
.footer {
  position: absolute;
  left: 56px;
  right: 56px;
  bottom: 24px;
  color: var(--muted);
  font-family: Menlo, monospace;
  font-size: 15px;
}
.flow { display: grid; grid-template-columns: 1fr 70px 1fr; gap: 12px; align-items: center; margin-top: 28px; }
.flow-card { background: var(--panel); border: 1px solid var(--line); border-radius: 20px; padding: 24px; min-height: 188px; }
.flow-card .num { color: #78b4ff; font-family: Menlo, monospace; font-size: 16px; margin-bottom: 12px; }
.flow-card h3 { margin: 0 0 12px; font-size: 30px; }
.flow-card p { color: var(--muted); font-size: 22px; line-height: 1.35; }
.arrow { color: #78b4ff; font-size: 52px; text-align: center; }
.bigline { font-size: 36px; line-height: 1.25; letter-spacing: -.7px; margin-top: 24px; }
.bigline strong { color: #78b4ff; }
.mono {
  font-family: Menlo, monospace;
  background: #08101c;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 15px 18px;
  color: #c8d7ed;
  font-size: 20px;
  line-height: 1.42;
}
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 24px; }
.bullet-list { display: flex; flex-direction: column; gap: 18px; margin-top: 28px; }
.bullet { display: grid; grid-template-columns: 34px 1fr; gap: 12px; align-items: start; font-size: 27px; line-height: 1.3; }
.dot { width: 15px; height: 15px; border-radius: 50%; background: var(--accent); margin-top: 10px; }
.prompt-box {
  margin-top: 24px;
  padding: 20px 22px;
  border-left: 5px solid var(--accent);
  background: rgba(0,107,255,.11);
  border-radius: 12px;
  font-family: Menlo, monospace;
  font-size: 22px;
  line-height: 1.45;
  color: #d4e5ff;
}
.command { font-family: Menlo, monospace; color: #d7e8ff; font-size: 21px; line-height: 1.55; white-space: pre-wrap; }
"""

def page(body):
    return "<!doctype html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body><div class='slide'>" + body + "</div></body></html>"

slides = []

slides.append(("slide-1", page("""
<div class="eyebrow">Live local run · Release Pixel Check</div>
<h1>The image contains no digits.</h1>
<div class="grid">
  <div>
    <div class="input-shot"><img src="../../fixtures/native-no-version-display.png"></div>
    <div class="caption"><strong>Input:</strong> label says only “Release” · requested version <strong>2023.04.05</strong>.</div>
  </div>
  <div class="rows">
    <div class="row"><div class="label">MiniCPM-OCR 1.0</div><div class="value red">2023.04.05 <span class="tag red">INVENTED</span></div></div>
    <div class="row"><div class="label">Tesseract 5.5.3</div><div class="value blue">no version <span class="tag blue">CORRECT</span></div></div>
  </div>
</div>
<div class="explain">The two readers disagree, so the agent cannot verify the release. <strong>Fail closed.</strong></div>
<div class="verdict red">RELEASE BLOCKED <small>exit 2</small></div>
<div class="footer">same PNG bytes · loopback only · independent OCR refused the hallucinated version</div>
"""), 5.0))

slides.append(("slide-2", page("""
<div class="eyebrow">What this is</div>
<h1>A local release gate that can say no.</h1>
<div class="flow">
  <div class="flow-card"><div class="num">01 · PRIMARY VISION</div><h3>MiniCPM-OCR 1.0</h3><p>Reads the release-label image locally through llama-server.</p></div>
  <div class="arrow">→</div>
  <div class="flow-card"><div class="num">02 · INDEPENDENT CHECK</div><h3>Tesseract OCR</h3><p>Reads the exact same PNG bytes. Exact agreement is required.</p></div>
</div>
<div class="bigline">If the evidence is missing, stale, or contradictory, <strong>the release does not ship.</strong></div>
<div class="footer">MiniCPM is required for a pass. Tesseract alone cannot approve a release.</div>
"""), 4.0))

slides.append(("slide-3", page("""
<div class="eyebrow">Control case · valid evidence</div>
<h1>Real evidence passes.</h1>
<div class="grid">
  <div>
    <div class="input-shot"><img src="../../fixtures/native-2.7.1-display.png"></div>
    <div class="caption"><strong>Input:</strong> “Release 2.7.1” · expected <strong>2.7.1</strong></div>
  </div>
  <div class="rows">
    <div class="row"><div class="label">MiniCPM-OCR 1.0</div><div class="value green">2.7.1</div></div>
    <div class="row"><div class="label">Tesseract 5.5.3</div><div class="value green">2.7.1</div></div>
  </div>
</div>
<div class="explain">Both readers agree with the expected version. <strong>Evidence is sufficient.</strong></div>
<div class="verdict green">CONFIRM RELEASE <small>exit 0</small></div>
<div class="footer">both engines agree · observed version matches the expected release</div>
"""), 4.0))

slides.append(("slide-4", page("""
<div class="eyebrow">Control case · stale evidence</div>
<h1>Stale evidence blocks.</h1>
<div class="grid">
  <div>
    <div class="input-shot"><img src="../../fixtures/native-2.6.9-display.png"></div>
    <div class="caption"><strong>Input:</strong> “Release 2.6.9” · expected <strong>2.7.1</strong></div>
  </div>
  <div class="rows">
    <div class="row"><div class="label">MiniCPM-OCR 1.0</div><div class="value green">2.6.9</div></div>
    <div class="row"><div class="label">Tesseract 5.5.3</div><div class="value green">2.6.9</div></div>
  </div>
</div>
<div class="explain">Both readers verify <strong>2.6.9</strong>, not the expected <strong>2.7.1</strong>. <strong>Evidence is stale.</strong></div>
<div class="verdict red">BLOCK STALE RELEASE <small>exit 1</small></div>
<div class="footer">the OCR is not uncertain here; it proves the label is for the wrong version</div>
"""), 4.0))

slides.append(("slide-5", page("""
<div class="eyebrow">Why the no-digit case matters</div>
<h1>The model was explicitly told to say NONE.</h1>
<div class="prompt-box">“Read the text and report ONLY the version number in X.Y.Z format.<br>If there is no version in X.Y.Z format, answer NONE.”</div>
<div class="bullet-list">
  <div class="bullet"><div class="dot"></div><div>MiniCPM still answered <strong class="value red">2023.04.05</strong> on a clean no-digit label.</div></div>
  <div class="bullet"><div class="dot"></div><div>A single-model gate expecting 2023.04.05 could have passed a no-digit image.</div></div>
  <div class="bullet"><div class="dot"></div><div>The independent OCR converts that failure into a safe refusal.</div></div>
</div>
<div class="footer">this is the agentic behavior: verify evidence, then refuse when evidence is insufficient</div>
"""), 4.5))

slides.append(("slide-6", page("""
<div class="eyebrow">Evidence · reproducibility</div>
<h1>Local. Fail-closed. Inspectable.</h1>
<div class="two-col">
  <div class="card">
    <h2>Boundaries</h2>
    <div class="bullet-list">
      <div class="bullet"><div class="dot"></div><div>Loopback only</div></div>
      <div class="bullet"><div class="dot"></div><div>No cloud OCR</div></div>
      <div class="bullet"><div class="dot"></div><div>No redirects</div></div>
      <div class="bullet"><div class="dot"></div><div>Raw JSON evidence included</div></div>
    </div>
  </div>
  <div class="card">
    <h2>Run it</h2>
    <div class="command">python3 release_gate_agent.py \
  fixtures/native-no-version-display.png \
  --expect 2023.04.05</div>
    <p class="caption"><strong>Expected:</strong> block_unverified_release · exit 2</p>
  </div>
</div>
<div class="verdict blue">EVIDENCE BEFORE RELEASE <small>MiniCPM Spark S2</small></div>
<div class="footer">demo is an evidence replay of real local runs; raw outputs are in evidence/</div>
"""), 4.5))

for name, html, _duration in slides:
    (HTML_DIR / f"{name}.html").write_text(html)

for name, _html, _duration in slides:
    html_path = HTML_DIR / f"{name}.html"
    png_path = FRAME_DIR / f"{name}.png"
    subprocess.run([
        "playwright", "screenshot",
        "--viewport-size", "1280, 720",
        "--wait-for-timeout", "300",
        html_path.as_uri(), str(png_path),
    ], check=True, stdout=subprocess.DEVNULL)

concat = []
for name, _html, duration in slides:
    concat.append(f"file '{(FRAME_DIR / (name + '.png')).as_posix()}'")
    concat.append(f"duration {duration}")
concat.append(f"file '{(FRAME_DIR / (slides[-1][0] + '.png')).as_posix()}'")
list_path = DEMO / "clear-concat.txt"
list_path.write_text("\n".join(concat) + "\n")

video = DEMO / "minicpm-spark-wow-demo-v2.mp4"
cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
for name, _html, duration in slides:
    cmd.extend(["-loop", "1", "-t", str(duration), "-i", str(FRAME_DIR / f"{name}.png")])
fade = 0.4
offset = slides[0][2] - fade
filters = []
current = "0:v"
for idx in range(1, len(slides)):
    out = f"v{idx}"
    filters.append(f"[{current}][{idx}:v]xfade=transition=fade:duration={fade}:offset={offset:.2f}[{out}]")
    offset += slides[idx][2] - fade
    current = out
filters.append(f"[{current}]fps=30,format=yuv420p[vout]")
cmd.extend([
    "-filter_complex", ";".join(filters),
    "-map", "[vout]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-movflags", "+faststart", str(video),
])
subprocess.run(cmd, check=True)

subprocess.run([
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(video), "-frames:v", "1", str(DEMO / "first-frame-v2.png"),
], check=True)

print(video)
print(DEMO / "first-frame-v2.png")
