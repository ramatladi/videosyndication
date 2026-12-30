#!/usr/bin/env python3
"""Draw the channel's own mark, wordmark, profile picture and banner from mark.svg (Chrome via Playwright)."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright
H = Path(__file__).parent
MARK = (H / "mark.svg").read_text()
F = "".join(f"@font-face{{font-family:Q;font-weight:{w};src:url(data:font/otf;base64,{base64.b64encode((H.parent/'assets'/f'Inter-{n}.otf').read_bytes()).decode()})}}" for w, n in ((600, "SemiBold"), (900, "Black")))
CSS = f"<style>{F}*{{margin:0;box-sizing:border-box}}body{{font-family:Q;color:#EAF6FA}}svg{{display:block}}</style>"
word = lambda px: f"<div style='display:flex;align-items:center;gap:{px*.28}px;font-size:{px}px;line-height:1;white-space:nowrap'><div style='flex:none;width:{px*1.5}px'>{MARK}</div><div><span style='font-weight:900'>Quantum</span> <span style='font-weight:600;color:#2BE4E6'>Cybersecurity</span></div></div>"
GROUND = "background:radial-gradient(circle at 50% 45%,#0E4358 0,#06202E 55%,#03101A 100%)"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def shot(name, w, h, body, clear):
        g = b.new_page(viewport={"width": w, "height": h}); g.set_content(CSS + body); g.wait_for_timeout(400)
        g.screenshot(path=str(H / name), omit_background=clear); g.close()
    shot("quantum-mark-512.png", 512, 512, MARK, True)
    shot("quantum-wordmark.png", 2300, 300, f"<div style='padding:25px 10px'>{word(140)}</div>", True)
    shot("avatar.png", 800, 800, f"<div style='width:800px;height:800px;display:grid;place-items:center;{GROUND}'><div style='width:560px'>{MARK}</div></div>", False)
    shot("banner.png", 2560, 1440, f"<div style='width:2560px;height:1440px;display:grid;place-items:center;{GROUND}'><div style='text-align:center'>{word(104)}<div style='font-size:44px;font-weight:600;margin-top:34px;color:#B9D3DE'>Real incidents, rebuilt from the evidence</div></div></div>", False)
    b.close()
from PIL import Image
im = Image.open(H / "quantum-wordmark.png"); im.crop(im.getbbox()).save(H / "quantum-wordmark.png")
