#!/usr/bin/env python3
"""MEME pilot charts in the SAWM & Basira style (same rendering as chart.py: SVG in a page, screenshotted by headless Chrome).
Writes assets/meme-pilot-results.png (mean of six tasks) and assets/meme-pilot-by-task.png (development episodes, by task).
SAWM & Basira rows: this repository's pilot runs (one run each, self-run). Paper rows: MEME paper (arXiv 2605.12477)."""
import shutil, subprocess, tempfile
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent; ASSETS = HERE.parent / "assets"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TASKS = ("Exact recall", "Aggregation", "Tracking", "Deletion", "Cascade", "Absence")
DEEP = ((8, 8), (5, 8), (6, 8), (0, 8), (0, 11), (0, 8))
EARLIER = ((8, 8), (6, 8), (5, 8), (3, 8), (0, 11), (0, 8))
CASCADE = ((8, 8), (5, 8), (5, 8), (3, 8), (4, 11), (1, 8))
OPUS = ((8, 8), (8, 8), (5, 8), (7, 8), (10, 11), (8, 8))  # same contexts as CASCADE, Claude Opus 5.5 reader
HELD_OUT_DEEP = ((8, 8), (4, 8), (5, 8), (1, 8), (0, 11), (0, 9))
HELD_OUT_CASCADE = ((8, 8), (2, 8), (6, 8), (1, 8), (4, 11), (0, 9))
macro = lambda rows: mean(n / d for n, d in rows)
W, H = 1600, 900

DEFS = ('<defs><linearGradient id="fond" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A0A0A"/><stop offset="1" stop-color="#000"/></linearGradient>'
        '<linearGradient id="moi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9A9A9A"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>'
        '<linearGradient id="nous" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5A5A5A"/><stop offset="1" stop-color="#9C9C9C"/></linearGradient>'
        '<linearGradient id="eux" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2E2E2E"/><stop offset="1" stop-color="#555"/></linearGradient></defs>')
CSS = """<style>.marque{font-family:"Archivo",sans-serif;font-size:30px;letter-spacing:.42em;fill:#FFF}.titre{font-family:"Archivo",sans-serif;font-size:40px;font-weight:500;fill:#FFF}
.axe{font-family:"JetBrains Mono",monospace;font-size:17px;fill:#8A8A8A}.nom{font-family:"Archivo",sans-serif;font-size:22px;font-weight:500;fill:#E6E6E6}.nom.moi{font-weight:700;fill:#FFF;font-size:23px}
.sous{font-family:"Archivo",sans-serif;font-size:14px;fill:#8A8A8A}.val{font-family:"JetBrains Mono",monospace;font-size:20px;fill:#FFF}.val.moi{fill:#000;font-weight:500}
.note{font-family:"JetBrains Mono",monospace;font-size:13px;fill:#8A8A8A}.col{font-family:"Archivo",sans-serif;font-size:17px;font-weight:600;fill:#BDBDBD}.col.moi{fill:#FFF}
.tache{font-family:"Archivo",sans-serif;font-size:22px;font-weight:500;fill:#E6E6E6}.cpt{font-family:"JetBrains Mono",monospace;font-size:19px;fill:#CFCFCF}.cpt.moi{fill:#FFF;font-weight:500}</style>"""


def frame(title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', DEFS,
            f'<rect width="{W}" height="{H}" rx="28" fill="url(#fond)"/>', '<image href="sawm-flower.svg" x="1330" y="-70" width="330" height="330" opacity=".10"/>',
            '<image href="sawm-flower.svg" x="-90" y="680" width="300" height="300" opacity=".08"/>', '<text x="70" y="96" class="marque">SAWM &amp; BASIRA</text>',
            '<line x1="70" y1="114" x2="384" y2="114" stroke="#FFF" stroke-width="2"/>', f'<text x="70" y="182" class="titre">{title}</text>']


def render(svg, out):
    html = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,300..800&family=JetBrains+Mono:wght@400;500&display=block" rel="stylesheet">'
            + CSS + '<style>html,body{margin:0;background:#fff}</style></head><body>' + "\n".join(svg) + "</svg></body></html>")
    page = HERE / "pilot.html"; page.write_text(html, encoding="utf-8"); prof = Path(tempfile.mkdtemp(prefix=".chrome-", dir=HERE))
    try:
        subprocess.run([CHROME, "--headless=new", f"--user-data-dir={prof}", "--hide-scrollbars", f"--window-size={W},{H}", "--force-device-scale-factor=2",
                        "--virtual-time-budget=15000", f"--screenshot={out}", page.as_uri()], check=True, capture_output=True)
    finally:
        shutil.rmtree(prof, ignore_errors=True); page.unlink()


def overall():
    rows = [("Claude Opus 4.7, given only the right facts", "paper, Table 20 · no memory system · 100 episodes", 0.91, "eux"),
            ("SAWM &amp; Basira + Claude Opus 5.5 reader", "write-time cascade · 8 development episodes · same contexts · separate configuration", macro(OPUS), "moi"),
            ("gpt-4.1-mini, given only the right facts", "paper, Table 20 · no memory system · 100 episodes", 0.70, "eux"),
            ("SAWM &amp; Basira, write-time cascade", "8 development episodes · gpt-4.1-mini reader", macro(CASCADE), "nous"),
            ("SAWM &amp; Basira, earlier declared-facts SDK", "8 development episodes · gpt-4.1-mini reader", macro(EARLIER), "nous"),
            ("MD-flat, best system in the paper", "paper, Table 2 · 100 episodes · gpt-4.1-mini reader", 0.42, "eux"),
            ("SAWM &amp; Basira, write-time cascade", "8 held-out episodes · gpt-4.1-mini reader", macro(HELD_OUT_CASCADE), "nous"),
            ("SAWM &amp; Basira, deep recall", "8 development episodes · gpt-4.1-mini reader", macro(DEEP), "nous"),
            ("SAWM &amp; Basira, original run", "production API · 100 episodes · gpt-4.1-mini reader", 0.37, "nous")]
    o = frame("MEME: mean of six tasks")
    L0, L1, Y0, PB, BH = 720.0, 1440.0, 236, 52, 34
    lx = lambda v: L0 + v * (L1 - L0)
    gt, gb = Y0 - 16, Y0 + (len(rows) - 1) * PB + BH + 4
    for v in (0, .25, .5, .75, 1):
        x = lx(v); o += [f'<line x1="{x:.1f}" y1="{gt}" x2="{x:.1f}" y2="{gb}" stroke="rgba(255,255,255,.10)" stroke-dasharray="3 5"/>',
                         f'<text x="{x:.1f}" y="{gb+26}" class="axe" text-anchor="middle">{v:.0%}</text>']
    for i, (name, sub, v, kind) in enumerate(rows):
        yb = Y0 + i * PB; xe = lx(v)
        if kind == "moi":
            o += [f'<rect x="66" y="{yb-4}" width="4" height="{BH+8}" fill="#FFF"/>', f'<text x="86" y="{yb+15}" class="nom moi">{name}</text>',
                  f'<text x="86" y="{yb+34}" class="sous">{sub}</text>', f'<rect x="{L0:.0f}" y="{yb}" width="{xe-L0:.1f}" height="{BH}" rx="7" fill="url(#moi)"/>',
                  f'<text x="{xe-14:.1f}" y="{yb+24}" class="val moi" text-anchor="end">{v:.1%}</text>']
        else:
            o += [f'<text x="70" y="{yb+15}" class="nom">{name}</text>', f'<text x="70" y="{yb+34}" class="sous">{sub}</text>',
                  f'<rect x="{L0:.0f}" y="{yb}" width="{xe-L0:.1f}" height="{BH}" rx="7" fill="url(#{kind})"/>',
                  f'<text x="{xe-14:.1f}" y="{yb+24}" class="val" text-anchor="end">{v:.1%}</text>']
    ny = gb + 62
    for k, t in enumerate(["SAWM & Basira pilots: one self-run each, MEME prompts, judge gpt-4o. The Opus 5.5 row reads the same contexts as the write-time cascade row;",
                           "MEME fixes gpt-4.1-mini as the reader, so it is a separate configuration. 3 of its 86 answers were blocked by the provider's safety filter and count as wrong.",
                           "Paper rows: MEME paper (arXiv 2605.12477), run by its authors on 100 episodes. Episode sets differ: this is not a ranking.",
                           "Every answer and verdict: github.com/SAWM-io/basira-meme"]):
        o.append(f'<text x="70" y="{ny+22*k}" class="note">{t.replace("&", "&amp;")}</text>')
    render(o, ASSETS / "meme-pilot-results.png")


def by_task():
    cols = [("Deep recall", DEEP, "eux"), ("Earlier SDK", EARLIER, "eux"), ("Write-time cascade", CASCADE, "nous"), ("+ Claude Opus 5.5 reader", OPUS, "moi")]
    o = frame("MEME by task: 8 development episodes")
    X0, CW, BW, Y0, RH = 400, 285, 175, 300, 62
    for j, (label, _, kind) in enumerate(cols):
        o.append(f'<text x="{X0 + j*CW}" y="{Y0-46}" class="col{" moi" if kind == "moi" else ""}">{label}</text>')
    o.append(f'<line x1="70" y1="{Y0-28}" x2="{X0 + 3*CW + BW + 80}" y2="{Y0-28}" stroke="rgba(255,255,255,.14)"/>')
    for i, task in enumerate(TASKS):
        y = Y0 + i * RH
        if task in ("Cascade", "Absence"):
            o.append(f'<rect x="58" y="{y-8}" width="{X0 + 3*CW + BW + 92 - 58}" height="{RH-12}" rx="10" fill="rgba(255,255,255,.05)"/>')
        o.append(f'<text x="70" y="{y+24}" class="tache">{task}</text>')
        for j, (_, rows, kind) in enumerate(cols):
            n, d = rows[i]; x = X0 + j * CW
            o.append(f'<rect x="{x}" y="{y+8}" width="{BW}" height="18" rx="5" fill="rgba(255,255,255,.08)"/>')
            if n: o.append(f'<rect x="{x}" y="{y+8}" width="{BW*n/d:.1f}" height="18" rx="5" fill="url(#{kind})"/>')
            o.append(f'<text x="{x+BW+12}" y="{y+24}" class="cpt{" moi" if kind == "moi" else ""}">{n}/{d}</text>')
    my = Y0 + 6 * RH + 6
    o.append(f'<text x="70" y="{my+14}" class="tache">Mean of six</text>')
    for j, (_, rows, kind) in enumerate(cols):
        o.append(f'<text x="{X0 + j*CW}" y="{my+14}" class="cpt{" moi" if kind == "moi" else ""}">{macro(rows):.1%}</text>')
    ny = my + 64
    for k, t in enumerate([f"Held-out episodes (pl_011 to pl_018, gpt-4.1-mini reader): Cascade {HELD_OUT_DEEP[4][0]}/{HELD_OUT_DEEP[4][1]} with deep recall, {HELD_OUT_CASCADE[4][0]}/{HELD_OUT_CASCADE[4][1]} with write-time cascade; Absence {HELD_OUT_DEEP[5][0]}/{HELD_OUT_DEEP[5][1]} and {HELD_OUT_CASCADE[5][0]}/{HELD_OUT_CASCADE[5][1]}.",
                           "Last column: the same contexts as write-time cascade, read by Claude Opus 5.5 instead of the imposed gpt-4.1-mini (separate configuration).",
                           "Development episodes pl_001 to pl_004 and pl_007 to pl_010; one self-run; MEME prompts; judge gpt-4o. github.com/SAWM-io/basira-meme"]):
        o.append(f'<text x="70" y="{ny+22*k}" class="note">{t}</text>')
    render(o, ASSETS / "meme-pilot-by-task.png")


if __name__ == "__main__":
    overall()
    by_task()
