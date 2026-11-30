#!/usr/bin/env python3
"""MEME results chart in the SAWM & Basira style. Other systems' figures are Table 2 of the MEME paper (arXiv 2605.12477):
all run by the paper's authors with gpt-4.1-mini. Basira: this repository's single run (overall = mean of six task accuracies)."""
import shutil, subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE.parent / "assets" / "meme-results.png"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ROWS = [("MD-flat", "paper, rewritten notes file", 0.42, False), ("In-context, no memory", "paper, whole history in the prompt", 0.41, False),
        ("SAWM & Basira Liquid Memory", "this run · production API · gpt-4.1-mini", 0.37, True), ("text-embedding-3-small", "paper, dense retrieval", 0.33, False),
        ("Mem0", "paper", 0.28, False), ("BM25", "paper, lexical retrieval", 0.25, False), ("Karpathy Wiki", "paper", 0.10, False), ("Graphiti", "paper", 0.03, False)]
W, H, L0, L1, Y0, PB, BH = 1600, 900, 640.0, 1360.0, 236, 56, 36
lx = lambda v: L0 + v / 0.5 * (L1 - L0)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     '<defs><linearGradient id="fond" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A0A0A"/><stop offset="1" stop-color="#000"/></linearGradient><linearGradient id="moi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9A9A9A"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient><linearGradient id="eux" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A3A3A"/><stop offset="1" stop-color="#6A6A6A"/></linearGradient></defs>',
     f'<rect width="{W}" height="{H}" rx="28" fill="url(#fond)"/>', '<image href="sawm-flower.svg" x="1330" y="-70" width="330" height="330" opacity=".10"/>',
     '<image href="sawm-flower.svg" x="-90" y="680" width="300" height="300" opacity=".08"/>', '<text x="70" y="96" class="marque">SAWM &amp; BASIRA</text>',
     '<line x1="70" y1="114" x2="384" y2="114" stroke="#FFF" stroke-width="2"/>', '<text x="70" y="182" class="titre">MEME: overall accuracy (mean of six tasks)</text>']
gt, gb = Y0 - 16, Y0 + (len(ROWS) - 1) * PB + BH + 4
for v in (0, .1, .2, .3, .4, .5):
    x = lx(v); o += [f'<line x1="{x:.1f}" y1="{gt}" x2="{x:.1f}" y2="{gb}" stroke="rgba(255,255,255,.10)" stroke-dasharray="3 5"/>', f'<text x="{x:.1f}" y="{gb+26}" class="axe" text-anchor="middle">{v:.1f}</text>']
for i, (n, sub, v, ours) in enumerate(ROWS):
    yb = Y0 + i * PB; xe = lx(v); n = n.replace("&", "&amp;")
    if ours: o += [f'<rect x="66" y="{yb-4}" width="4" height="{BH+8}" fill="#FFF"/>', f'<text x="86" y="{yb+16}" class="nom moi">{n}</text>', f'<text x="86" y="{yb+36}" class="sous">{sub}</text>',
                   f'<rect x="{L0:.0f}" y="{yb}" width="{xe-L0:.1f}" height="{BH}" rx="7" fill="url(#moi)"/>', f'<text x="{xe-14:.1f}" y="{yb+25}" class="val moi" text-anchor="end">{v:.2f}</text>']
    else: o += [f'<text x="70" y="{yb+16}" class="nom">{n}</text>', f'<text x="70" y="{yb+36}" class="sous">{sub}</text>', f'<rect x="{L0:.0f}" y="{yb}" width="{max(xe-L0,2):.1f}" height="{BH}" rx="7" fill="url(#eux)"/>',
                f'<text x="{xe+12:.1f}" y="{yb+25}" class="val">{v:.2f}</text>']
ny = gb + 66
for k, t in enumerate(["Not the best: MD-flat and the in-context baseline score higher. One run, self-run; the paper's figures were run by its own authors.",
                       "The answering model is fixed by the test (gpt-4.1-mini): with only the right facts it reaches 0.70, so that model caps every system's score.",
                       "Details, every answer and the failure analysis: github.com/SAWM-io/basira-meme"]): o.append(f'<text x="70" y="{ny+24*k}" class="note">{t}</text>')
css = """<style>.marque{font-family:"Archivo",sans-serif;font-size:30px;letter-spacing:.42em;fill:#FFF}.titre{font-family:"Archivo",sans-serif;font-size:40px;font-weight:500;fill:#FFF}
.axe{font-family:"JetBrains Mono",monospace;font-size:17px;fill:#8A8A8A}.nom{font-family:"Archivo",sans-serif;font-size:23px;font-weight:500;fill:#E6E6E6}.nom.moi{font-weight:700;fill:#FFF;font-size:24px}
.sous{font-family:"Archivo",sans-serif;font-size:14px;fill:#8A8A8A}.val{font-family:"JetBrains Mono",monospace;font-size:20px;fill:#FFF}.val.moi{fill:#000;font-weight:500}.note{font-family:"JetBrains Mono",monospace;font-size:13px;fill:#8A8A8A}</style>"""
html = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,300..800&family=JetBrains+Mono:wght@400;500&display=block" rel="stylesheet">' + css + '<style>html,body{margin:0;background:#fff}</style></head><body>' + "\n".join(o) + "</svg></body></html>")
p = HERE / "chart.html"; p.write_text(html, encoding="utf-8"); prof = Path(tempfile.mkdtemp(prefix=".chrome-", dir=HERE))
try: subprocess.run([CHROME, "--headless=new", f"--user-data-dir={prof}", "--hide-scrollbars", "--window-size=1600,900", "--force-device-scale-factor=2", "--virtual-time-budget=15000", f"--screenshot={OUT}", p.as_uri()], check=True, capture_output=True)
finally: shutil.rmtree(prof, ignore_errors=True)
p.unlink()


# ---- by-task chart and social card -------------------------------------------------------------------------
TASKS = ["Exact Recall", "Aggregation", "Tracking", "Deletion", "Cascade", "Absence"]
SYS = [("SAWM & Basira", [1.00, 0.29, 0.75, 0.16, 0.04, 0.01], True), ("MD-flat (paper)", [0.94, 0.45, 0.77, 0.25, 0.05, 0.06], False),
       ("In-context (paper)", [1.00, 0.27, 0.69, 0.45, 0.03, 0.03], False), ("Mem0 (paper)", [0.67, 0.35, 0.43, 0.21, 0.03, 0.00], False), ("BM25 (paper)", [1.00, 0.05, 0.16, 0.27, 0.02, 0.00], False)]


def page(parts, extra=""):
    return ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,300..800&family=JetBrains+Mono:wght@400;500&display=block" rel="stylesheet">' + css + extra + '<style>html,body{margin:0;background:#fff}</style></head><body>' + "\n".join(parts) + "</svg></body></html>")


def shot(html_text, name, w, h, scale=2):
    pg = HERE / (name + ".html"); pg.write_text(html_text, encoding="utf-8"); pr = Path(tempfile.mkdtemp(prefix=".chrome-", dir=HERE))
    try: subprocess.run([CHROME, "--headless=new", f"--user-data-dir={pr}", "--hide-scrollbars", f"--window-size={w},{h}", f"--force-device-scale-factor={scale}", "--virtual-time-budget=15000", f"--screenshot={HERE.parent/'assets'/(name+'.png')}", pg.as_uri()], check=True, capture_output=True)
    finally: shutil.rmtree(pr, ignore_errors=True)
    pg.unlink()


head = o[:11]  # svg open, defs, background, flowers, brand, rule  (title replaced below)
def header(title): return head[:7] + [f'<text x="70" y="182" class="titre">{title}</text>']
css += "<style>.pan{font-family:'Archivo',sans-serif;font-size:22px;font-weight:600;fill:#FFF}.pn{font-family:'Archivo',sans-serif;font-size:15px;fill:#CFCFCF}.pn.moi{fill:#FFF;font-weight:700}.pv{font-family:'JetBrains Mono',monospace;font-size:14px;fill:#FFF}.pv.moi{fill:#000;font-weight:500}</style>"
q = header("MEME: accuracy by task")
for k, t in enumerate(TASKS):
    x0, y0 = 70 + (k % 3) * 510, 232 + (k // 3) * 300
    q.append(f'<text x="{x0}" y="{y0}" class="pan">{t}</text>'); bx, bw = x0 + 150, 270
    for i, (n, vals, ours) in enumerate(SYS):
        yb = y0 + 18 + i * 42; v = vals[k]; w = max(v * bw, 2)
        q += [f'<text x="{x0}" y="{yb+19}" class="pn{" moi" if ours else ""}">{n.replace("&","&amp;")}</text>', f'<rect x="{bx}" y="{yb}" width="{w:.1f}" height="26" rx="5" fill="url(#{"moi" if ours else "eux"})"/>']
        q.append(f'<text x="{bx+w+8:.1f}" y="{yb+19}" class="pv">{v:.2f}</text>')
q.append('<text x="70" y="860" class="note">Paper figures: Table 2 of the MEME paper, run by its authors (gpt-4.1-mini). SAWM &amp; Basira: one self-run, same answering model and judge. Not a ranking.</text>')
shot(page(q), "meme-by-task", 1600, 900)

card = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="627" viewBox="0 0 1200 627">', o[1], '<rect width="1200" height="627" rx="26" fill="url(#fond)"/>',
        '<image href="sawm-flower.svg" x="860" y="-80" width="400" height="400" opacity=".10"/>', '<text x="64" y="86" class="marque" style="font-size:26px">SAWM &amp; BASIRA</text>',
        '<line x1="64" y1="104" x2="344" y2="104" stroke="#FFF" stroke-width="2"/>', '<text x="64" y="176" class="titre" style="font-size:46px;font-weight:600">MEME benchmark</text>',
        '<text x="64" y="214" class="sous" style="font-size:21px">Multi-entity and evolving memory: updates, deletions, dependencies</text>',
        '<text x="64" y="388" style="font-family:Archivo;font-size:150px;font-weight:700;fill:url(#moi)">0.37</text>',
        '<text x="64" y="428" class="note" style="font-size:16px">overall, mean of six tasks · one run · production Basira API · gpt-4.1-mini (fixed by the test)</text>']
for i, (v, l) in enumerate([("1.00", "Exact recall"), ("0.75", "Tracking"), ("0.29", "Aggregation"), ("0.04", "Cascade")]):
    x = 64 + i * 276; card += [f'<line x1="{x}" y1="470" x2="{x+236}" y2="470" stroke="rgba(255,255,255,.22)"/>', f'<text x="{x}" y="518" style="font-family:JetBrains Mono;font-size:34px;font-weight:500;fill:#FFF">{v}</text>', f'<text x="{x}" y="548" class="sous" style="font-size:17px">{l}</text>']
card.append('<text x="64" y="596" class="note">Best in the paper: 0.42. Every answer published · github.com/SAWM-io/basira-meme</text>')
shot(page(card), "meme-card", 1200, 627)
