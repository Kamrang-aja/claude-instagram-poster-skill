#!/usr/bin/env python3
"""Render Instagram posts (1080x1350 PNG) in the editorial-poster style from brand.json + feed.json.

Usage:
  python render.py <brand.json> <feed.json> [--only PREFIX] [--workers 4]

Output: <feed.out>/<post id>/01.png (02.png ... for carousels), plus <feed.grid> (profile-grid preview,
newest first) and <feed.grid>-semua.png (every image, for checking). Field reference: references/templates.md
"""
import argparse
import base64
import html
import json
import math
import random
import re
import shutil
import subprocess
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser():
    for b in BROWSERS:
        if Path(b).exists():
            return b
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    raise SystemExit("Edge/Chrome tidak ditemukan. Install Microsoft Edge atau Google Chrome.")


# ---------- brand ----------
B = {}
C = {}
ASSETS = Path(".")


def load_brand(path):
    global B, C
    B = json.loads(Path(path).read_text(encoding="utf-8"))
    c = B["colors"]
    C = {
        "primary": c["primary"],
        "primary_light": c.get("primary_light", c["primary"]),
        "primary_dark": c.get("primary_dark", c["primary"]),
        "paper": c.get("paper", "#F7F5F0"),
        "ink": c.get("ink", "#18181B"),
        "dark": c.get("dark", "#0C0C0E"),
        "glow": c.get("glow", c.get("primary_light", c["primary"])),
    }
    logo = B.get("logo")
    if logo:
        p = Path(path).parent / logo
        if not p.exists():
            print(f"peringatan: logo {p} tidak ditemukan, dirender tanpa ikon")
            return
        mime = "image/svg+xml" if p.suffix == ".svg" else "image/png"
        B["_logo"] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def esc(s):
    return html.escape(str(s), quote=False)


def img(name):
    return (ASSETS / name).resolve().as_uri()


class T:
    """Theme for one background: paper (light), primary (brand color, striped), dark."""

    def __init__(self, bg):
        self.bg = bg
        p, pl, pd = C["primary"], C["primary_light"], C["primary_dark"]
        if bg == "primary":
            self.css = f"repeating-linear-gradient(135deg,rgba(255,255,255,.06) 0 28px,transparent 28px 56px),radial-gradient(circle at 72% 15%,{pl},{p} 45%,{pd})"
            self.fg, self.mut, self.dark, self.acc = "#fff", "rgba(255,255,255,.82)", True, "#fff"
            self.cta = ("#fff", p)
        elif bg == "dark":
            self.css = f"radial-gradient(circle at 85% 5%,{C['glow']}33,transparent 45%),{C['dark']}"
            self.fg, self.mut, self.dark, self.acc = "#FAFAFA", "#A1A1AA", True, pl
            self.cta = (p, "#fff")
        else:
            self.css = C["paper"]
            self.fg, self.mut, self.dark, self.acc = C["ink"], "#52525B", False, p
            self.cta = (C["ink"], "#fff")

    def md(self, s):
        """*kata* = aksen (warna di latar terang, blok sorotan di latar biru/gelap), \\n = baris baru."""
        s = esc(s)
        if self.bg == "paper":
            rep = rf'<span style="color:{C["primary"]}">\1</span>'
        elif self.bg == "primary":
            rep = rf'<span class="blk" style="background:#fff;color:{C["primary"]}">\1</span>'
        else:
            rep = rf'<span class="blk" style="background:{C["primary"]};color:#fff">\1</span>'
        return re.sub(r"\*(.+?)\*", rep, s).replace("\n", "<br>")


def fit(text, maxw, base, k=0.49):
    """Ukuran font condensed supaya baris terpanjang muat di maxw px (pakai \\n untuk memotong baris)."""
    longest = max(len(l.replace("*", "")) for l in str(text).split("\n"))
    return int(min(base, maxw / max(1, longest * k)))


def css():
    f = B["fonts"]
    return f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:'{f['body']}',sans-serif}}
.p>*{{position:absolute}}
.cond{{font-family:'{f['display']}';font-stretch:{f.get('display_stretch', '100%')};font-weight:900;text-transform:uppercase;line-height:.88;letter-spacing:-.005em}}
.head{{font-family:'{f['head']}';font-weight:800;letter-spacing:-.03em;line-height:1.08}}
.mono{{font-family:'{f['mono']}',monospace;letter-spacing:.14em;text-transform:uppercase;font-weight:700}}
.shadow{{box-shadow:0 30px 70px rgba(0,0,0,.28)}}
.blk{{padding:0 .08em;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.c{{left:80px;right:80px;top:170px;bottom:130px;display:flex;flex-direction:column;z-index:5}}
.c>*{{position:relative}}
.cta{{align-self:flex-start;font-family:'{f['head']}';font-weight:800;font-size:34px;letter-spacing:-.02em;line-height:1.2;padding:20px 34px;border-radius:999px;box-shadow:0 14px 34px rgba(0,0,0,.18)}}
.card{{background:#fff;color:{C['ink']};border-radius:20px;box-shadow:0 14px 34px rgba(0,0,0,.16)}}
.sub{{font-size:34px;line-height:1.4}}
.kick{{align-self:flex-start;font-family:'{f['display']}';font-stretch:{f.get('display_stretch', '100%')};font-weight:900;text-transform:uppercase;font-size:40px;line-height:1;padding:9px 20px 5px;transform:rotate(-2deg)}}
"""


def logo(t):
    name = esc(B.get("name", ""))
    fg = "#FAFAFA" if t.dark else C["ink"]
    box = "rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22)" if t.dark else C["ink"]
    icon = f'<div style="width:48px;height:48px;border-radius:12px;background:{box};display:grid;place-items:center"><img src="{B["_logo"]}" style="width:26px"></div>' if B.get("_logo") else ""
    dot = f'<i style="width:9px;height:9px;border-radius:50%;background:{"#fff" if t.bg == "primary" else C["primary"]};margin:16px 0 0 -9px"></i>' if B.get("logo_dot") else ""
    return f'<div style="left:80px;top:64px;display:flex;align-items:center;gap:12px;z-index:20">{icon}<span class="head" style="font-size:28px;color:{fg};letter-spacing:-.02em">{name}</span>{dot}</div>'


def chrome(t, label, page, foot_fg=None):
    lab = f'<div class="mono" style="right:80px;top:78px;font-size:20px;color:{t.mut if t.dark else C["primary"]};z-index:20">{esc(label)}</div>' if label else ""
    right = f"{page} · {B.get('site', '')}" if page else B.get("site", "")
    foot = f'<div class="mono" style="left:80px;right:80px;bottom:56px;display:flex;justify-content:space-between;font-size:20px;color:{foot_fg or t.mut};z-index:20"><span>{esc(B.get("handle", ""))}</span><span>{esc(right)}</span></div>'
    return logo(t) + lab + foot


def kicker(t, text):
    if not text:
        return ""
    bg, fg = (("#fff", C["primary"]) if t.bg == "primary" else (C["primary"], "#fff"))
    return f'<div class="kick" style="background:{bg};color:{fg}">{esc(text)}</div>'


def cta(t, text, mt="auto"):
    if not text:
        return ""
    bg, fg = t.cta
    return f'<div class="cta" style="margin-top:{mt};background:{bg};color:{fg}">{t.md(text)}</div>'


def browser(m, x, y, w, h, rot=0, z=5):
    return f'''<div class="shadow" style="left:{x}px;top:{y}px;width:{w}px;border-radius:18px;overflow:hidden;background:#fff;transform:rotate({rot}deg);z-index:{z}">
<div style="height:44px;display:flex;align-items:center;gap:8px;padding:0 18px;background:#F1F1EF;border-bottom:1px solid #E4E4E0">
<i style="width:12px;height:12px;border-radius:50%;background:#D4D4D8"></i><i style="width:12px;height:12px;border-radius:50%;background:#D4D4D8"></i><i style="width:12px;height:12px;border-radius:50%;background:#D4D4D8"></i>
<span class="mono" style="font-size:15px;color:#71717A;letter-spacing:.04em;text-transform:none;margin-left:12px;font-weight:500">{esc(m.get("url", ""))}</span></div>
<img src="{img(m["img"])}" style="display:block;width:100%;height:{h}px;object-fit:cover;object-position:{m.get("pos", "top")}"></div>'''


def phone(m, x, y, w, h, rot=0, z=6):
    return f'<div class="shadow" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:38px;border:10px solid #111;overflow:hidden;background:#111;transform:rotate({rot}deg);z-index:{z}"><img src="{img(m["mobile"])}" style="width:100%;height:100%;object-fit:cover;object-position:top"></div>'


def diagonal(top_left="62%", top_right="34%"):
    p, pl, pd = C["primary"], C["primary_light"], C["primary_dark"]
    return f'<div style="inset:0;background:linear-gradient(160deg,{pl},{p} 50%,{pd});clip-path:polygon(0 {top_left},100% {top_right},100% 100%,0 100%)"></div>'


# ---------- templates ----------
def t_ulang(p, t, rnd):
    word = p["word"]
    n = p.get("repeat", 5)
    size = fit(word, 1000, 260)
    acc = t.acc
    rows = "".join(
        f'<div class="cond" style="font-size:{size}px;text-align:center;{"color:" + acc if k % 2 == 0 else "color:transparent;-webkit-text-stroke:3px " + acc}">{esc(word)}</div>'
        for k in range(n))
    out = f'<div style="left:0;right:0;top:150px;bottom:120px;display:flex;flex-direction:column;justify-content:center;z-index:1">{rows}</div>'
    m = p.get("mockup")
    if m:
        out += browser(m, 150, 420, 720, 400, -5)
        if m.get("mobile"):
            out += phone(m, 780, 640, 210, 420, 8)
    elif p.get("card"):
        out += f'<div class="card head" style="left:170px;right:170px;top:560px;padding:44px 48px;font-size:52px;text-align:center;transform:rotate(-3deg);z-index:6">{T("paper").md(p["card"])}</div>'
    s = p.get("sticker")
    if s:
        sb, sf = ((C["ink"], "#fff") if t.bg == "primary" else (C["primary"], "#fff"))
        out += f'''<div style="left:70px;top:930px;width:250px;height:250px;border-radius:50%;background:{sb};border:8px solid {C["paper"] if t.bg == "paper" else "#fff"};transform:rotate(-12deg);display:grid;place-items:center;text-align:center;color:{sf};z-index:8;box-shadow:0 16px 40px rgba(0,0,0,.3)">
<div><div class="mono" style="font-size:20px">{esc(s.get("top", ""))}</div><div class="head" style="font-size:{min(58, int(230 / max(1, len(s.get("big", "")) * .55)))}px">{esc(s.get("big", ""))}</div><div class="mono" style="font-size:16px;opacity:.85">{esc(s.get("bottom", ""))}</div></div></div>'''
    return out


def torn(rnd, n=26, amp=2.2):
    top = [f"{i * 100 / n:.1f}% {rnd.uniform(0, amp):.1f}%" for i in range(n + 1)]
    bot = [f"{100 - i * 100 / n:.1f}% {100 - rnd.uniform(0, amp):.1f}%" for i in range(n + 1)]
    return "polygon(" + ",".join(top + bot) + ")"


def tape(pos, rot):
    return f'<div style="position:absolute;{pos};width:170px;height:52px;background:rgba(255,255,255,.6);transform:rotate({rot}deg);z-index:12;box-shadow:0 2px 6px rgba(0,0,0,.08)"></div>'


def t_kertas(p, t, rnd):
    paper = T("paper")
    pill = ""
    if p.get("pill"):
        glow = C["glow"]
        ptxt = re.sub(r"\*(.+?)\*", lambda m: f'<span style="color:{glow}">{m.group(1)}</span>', esc(p["pill"]))
        pill = f'<div class="head" style="margin-top:34px;background:{C["ink"]};color:#fff;font-size:34px;padding:18px 34px;border-radius:999px">{ptxt}</div>'
    title = p.get("title", "")
    accent = p.get("accent", "")
    body = f'''<div class="mono" style="font-size:24px;color:#71717A">{esc(p.get("kicker", ""))}</div>
<div class="cond fit" style="width:100%;font-size:{fit(title, 690, 150)}px;color:{C["ink"]};margin-top:18px">{paper.md(title)}</div>
<div class="cond fit" style="width:100%;font-size:{fit(accent, 700, 190)}px;color:{C["primary"]}">{esc(accent).replace(chr(10), "<br>")}</div>
<div style="font-size:32px;line-height:1.35;color:#3F3F46;margin-top:26px">{esc(p.get("sub", "")).replace(chr(10), "<br>")}</div>{pill}'''
    out = f'''<div style="left:110px;top:200px;width:860px;transform:rotate(-3deg);z-index:5">
<div style="background:{C["paper"]};clip-path:{torn(rnd)};padding:96px 80px;display:flex;flex-direction:column;align-items:center;text-align:center;box-shadow:0 30px 60px rgba(0,0,0,.3)">{body}</div>
{tape("left:30px;top:-24px", -18)}{tape("right:-30px;bottom:-26px", -14)}</div>'''
    if p.get("cta"):
        out += f'<div class="head" style="left:0;right:0;top:1150px;text-align:center;font-size:40px;color:{t.fg};z-index:8">{esc(p["cta"])}</div>'
    return out


def t_berita(p, t, rnd):
    paper = T("paper")
    head = p["headline"]
    lines = "".join(f'<i style="display:block;height:12px;width:{rnd.randint(70, 100)}%;background:#D4D4D0;border-radius:3px;margin-top:16px"></i>' for _ in range(7))
    pic = f'<div style="display:grid;grid-template-columns:1.1fr 1fr;gap:32px;margin-top:34px"><img src="{img(p["image"])}" style="width:100%;height:260px;object-fit:cover;object-position:top;border-radius:6px"><div>{lines}</div></div>' if p.get("image") else ""
    l, r = p.get("masthead", ["Kabar Usaha", ""])
    src = ""
    if p.get("sources"):  # tampilkan sumber berita supaya bisa dicek pembaca
        src = f'<div class="mono" style="font-size:17px;letter-spacing:.06em;text-transform:none;font-weight:500;color:#71717A;border-top:1px solid #D4D4D0;margin-top:26px;padding-top:14px">Sumber: {esc(" · ".join(p["sources"]))}</div>'
    return f'''<div style="left:110px;top:285px;width:860px;background:{C["paper"]};transform:rotate(3deg);z-index:5;box-shadow:0 40px 90px rgba(0,0,0,.55);padding:56px 60px 60px">
<div class="mono" style="display:flex;justify-content:space-between;font-size:18px;color:#71717A;border-bottom:4px double {C["ink"]};padding-bottom:14px"><span>{esc(l)}</span><span>{esc(r)}</span></div>
<div class="cond fit" style="width:100%;font-size:{fit(head, 740, 128)}px;color:{C["ink"]};margin-top:30px">{paper.md(head)}</div>{pic}
<div style="font-size:28px;line-height:1.4;color:#3F3F46;margin-top:28px">{esc(p.get("sub", ""))}</div>{src}</div>
<div class="cond" style="left:40px;top:115px;background:{C["primary"] if t.bg != "primary" else C["ink"]};color:#fff;font-size:76px;padding:14px 34px 10px;transform:rotate(-6deg);z-index:9;box-shadow:0 18px 40px rgba(0,0,0,.35)">{esc(p.get("banner", "Breaking news"))}</div>'''


def t_quote(p, t, rnd):
    size = p.get("size", 112)
    parts = []
    for text, style in p["lines"]:
        if style == "t":
            parts.append(f'<span class="head" style="display:inline-block;color:{t.mut};font-size:54px;margin:22px 0 4px">{esc(text)}</span>')
        else:
            bg, fg = ("#fff", C["ink"]) if style == "w" else ((C["ink"], "#fff") if t.bg == "primary" else (C["primary"], "#fff"))
            parts.append(f'<span class="cond" style="display:inline-block;background:{bg};color:{fg};font-size:{fit(text, 840, size)}px;padding:10px 26px 2px;margin-top:14px">{esc(text)}</span>')
    icon = ""
    if p.get("icon") == "sad":
        col = C["glow"]
        icon = f'''<svg style="right:80px;top:1030px;z-index:3;opacity:.9" width="216" height="180" viewBox="0 0 300 250" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round">
<rect x="6" y="6" width="288" height="238" rx="22"/><path d="M6 56h288"/><circle cx="34" cy="31" r="6"/><circle cx="56" cy="31" r="6"/>
<circle cx="110" cy="130" r="8" fill="{col}"/><circle cx="190" cy="130" r="8" fill="{col}"/><path d="M110 196c22-26 58-26 80 0"/></svg>'''
    qc = "#fff" if t.bg == "primary" else C["primary"]
    return f'''<div class="c"><div class="head" style="font-size:260px;color:{qc};line-height:.75;height:150px">“</div>
<div style="margin-top:40px;width:860px">{"<br>".join(parts)}</div>
<div class="mono" style="font-size:22px;color:{t.mut};margin-top:40px">{esc(p.get("author", ""))}</div>
<div style="font-size:30px;line-height:1.4;color:{t.fg};opacity:.9;width:600px;margin-top:auto">{esc(p.get("sub", ""))}</div></div>{icon}'''


def t_spotlight(p, t, rnd):
    title = p["title"]
    size = fit(title, 920, 200 if "\n" not in title else 140)
    out = diagonal("58%", "30%")
    out += f'<div class="cond fit" style="left:76px;right:80px;top:150px;font-size:{size}px;color:{t.fg};z-index:2">{t.md(title) if t.bg != "paper" else T("paper").md(title)}</div>'
    if p.get("subtitle"):
        out += f'<div class="head" style="left:82px;top:{150 + int(size * .92) * (title.count(chr(10)) + 1) + 18}px;font-size:36px;color:{t.mut};z-index:2">{esc(p["subtitle"])}</div>'
    m = p.get("mockup")
    if m:
        out += browser(m, 130, 470, 760, 430, -3)
        if m.get("mobile"):
            out += phone(m, 800, 560, 200, 400, 6)
    spots = [(70, 930, -4), (420, 995, 3), (120, 1085, 2)]
    for (x, y, rot), text in zip(spots, p.get("pills", [])):
        out += f'<div class="head card" style="left:{x}px;top:{y}px;font-size:28px;letter-spacing:-.01em;padding:18px 26px;border-radius:16px;transform:rotate({rot}deg);z-index:9;display:flex;align-items:center;gap:12px"><i style="width:14px;height:14px;border-radius:50%;background:{C["primary"]}"></i>{esc(text)}</div>'
    return out


def t_tebak(p, t, rnd):
    word = p["word"]
    n = len(word)
    w = int(min(128, (920 - 18 * (n - 1)) / n))
    tiles = "".join(
        f'<div class="cond" style="width:{w}px;height:{int(w * 1.17)}px;border-radius:14px;display:grid;place-items:center;font-size:{int(w * .86)}px;{"background:#fff;color:" + C["ink"] if ch != "_" else "border:4px dashed rgba(255,255,255,.75);color:transparent"}">{esc(ch) if ch != "_" else "?"}</div>'
        for ch in word)
    title = p.get("title", "Ayo\ntebak!")
    return f'''<div class="cond" style="right:-30px;top:120px;font-size:620px;color:transparent;-webkit-text-stroke:4px {C["glow"]}88;transform:rotate(12deg)">?</div>
<div class="cond" style="left:80px;top:230px;font-size:{fit(title, 760, 220)}px;color:#fff;z-index:2">{esc(title).replace(chr(10), "<br>")}</div>
<div style="left:80px;top:690px;display:flex;gap:18px;z-index:2">{tiles}</div>
<div style="left:80px;top:900px;width:860px;font-size:34px;line-height:1.45;color:#fff;z-index:2"><span class="mono" style="font-size:22px;color:{C["glow"]}">{esc(p.get("hint_label", "Petunjuk"))}</span><br>{esc(p.get("hint", ""))}</div>
<div class="head" style="left:80px;top:1100px;background:#fff;color:{C["primary"]};font-size:34px;padding:18px 32px;border-radius:999px;z-index:2">{esc(p.get("cta", "Tulis jawaban di komentar"))}</div>'''


def t_pilih(p, t, rnd):
    title = p["title"]
    opts = p["options"]
    st = ""
    if p.get("statement"):
        st = f'<div class="card head" style="margin-top:44px;padding:40px 44px;font-size:50px;transform:rotate(-2deg)">{esc(p["statement"])}</div>'
    alt_bg = C["ink"] if t.bg == "primary" else C["primary"]

    def card(o, k, two):
        bg, fg, sub = ("#fff", C["ink"], "#71717A") if (k % 2 == 0 or not two) else (alt_bg, "#fff", "rgba(255,255,255,.75)")
        key = f'<div class="cond" style="width:84px;height:84px;flex:none;border-radius:50%;display:grid;place-items:center;font-size:58px;background:{fg};color:{bg}">{esc(o.get("key", "ABC"[k]))}</div>'
        lab = f'<div class="mono" style="font-size:20px;color:{sub};margin-bottom:10px">{esc(o["label"])}</div>' if o.get("label") else ""
        txt = f'<div class="cond" style="font-size:{fit(o["text"], 330 if two else 640, 64)}px;line-height:.95">{esc(o["text"]).replace(chr(10), "<br>")}</div>'
        rot = (-2.5 if k % 2 == 0 else 2.5) if two else (-1.2 if k % 2 == 0 else 1.2)
        if two:
            return f'<div style="background:{bg};color:{fg};border-radius:22px;padding:34px;box-shadow:0 16px 40px rgba(0,0,0,.2);transform:rotate({rot}deg);{"margin-top:46px" if k else ""}">{key}<div style="margin-top:22px">{lab}{txt}</div></div>'
        return f'<div style="background:{bg};color:{fg};border-radius:22px;padding:26px 30px;box-shadow:0 16px 40px rgba(0,0,0,.2);transform:rotate({rot}deg);display:flex;gap:26px;align-items:center">{key}<div>{lab}{txt}</div></div>'

    two = len(opts) == 2
    cards = "".join(card(o, k, two) for k, o in enumerate(opts))
    grid = f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:50px;align-items:start">{cards}</div>' if two else f'<div style="display:flex;flex-direction:column;gap:22px;margin-top:44px">{cards}</div>'
    return f'''<div class="c" style="justify-content:center">{kicker(t, p.get("kicker"))}
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, 150)}px;margin-top:30px">{t.md(title)}</div>{st}{grid}{cta(t, p.get("cta"), "56px")}</div>'''


def t_daftar(p, t, rnd):
    title = p["title"]
    items = "".join(
        f'<div class="card head" style="align-self:flex-start;display:flex;gap:20px;align-items:center;padding:20px 30px 20px 20px;font-size:{p.get("item_size", 40)}px;letter-spacing:-.02em;transform:rotate({-1.4 if k % 2 == 0 else 1.4}deg);{"margin-left:50px" if k % 2 else ""}">'
        f'<span class="cond" style="flex:none;width:62px;height:62px;border-radius:50%;display:grid;place-items:center;background:{C["primary"]};color:#fff;font-size:40px">{k + 1}</span>{esc(it)}</div>'
        for k, it in enumerate(p["items"]))
    deco = diagonal("90%", "80%") if t.bg == "paper" else ""
    return f'''{deco}<div class="c" style="justify-content:center;padding-bottom:{60 if deco else 0}px">{kicker(t, p.get("kicker"))}
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, 140)}px;margin-top:30px">{t.md(title)}</div>
<div style="display:flex;flex-direction:column;gap:22px;margin-top:48px">{items}</div>
{cta(t, p.get("cta"), "56px")}</div>'''


def t_harga(p, t, rnd):
    title = p["title"]
    hi = p.get("highlight", 1)
    rows = ""
    for k, (name, desc, price) in enumerate(p["rows"]):
        on = k == hi
        bg, fg, sub, pc = (C["primary"], "#fff", "rgba(255,255,255,.8)", "#fff") if on else ("#fff", C["ink"], "#52525B", C["primary"])
        rows += f'''<div style="display:flex;justify-content:space-between;align-items:center;background:{bg};color:{fg};border-radius:20px;padding:28px 34px;box-shadow:0 14px 34px rgba(0,0,0,.2);{"transform:rotate(-1.5deg);" if on else ""}">
<div><div class="cond" style="font-size:60px">{esc(name)}</div><div style="font-size:25px;color:{sub};margin-top:6px">{esc(desc)}</div></div><div class="cond" style="font-size:{fit(price, 330, 76)}px;color:{pc}">{esc(price)}</div></div>'''
    note = f'<div class="mono" style="font-size:20px;color:{t.mut};margin-top:24px;letter-spacing:.06em;text-transform:none;font-weight:500">{esc(p["note"])}</div>' if p.get("note") else ""
    return f'''<div class="c">{kicker(t, p.get("kicker"))}
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, 140)}px;margin-top:30px">{t.md(title)}</div>
<div class="sub" style="color:{t.mut};margin-top:18px">{esc(p.get("sub", ""))}</div>
<div style="display:flex;flex-direction:column;gap:18px;margin-top:40px">{rows}</div>{note}{cta(t, p.get("cta"))}</div>'''


def t_poin(p, t, rnd):
    title = p["title"]
    ghost = {"paper": C["primary"] + "55", "primary": "rgba(255,255,255,.35)", "dark": C["glow"] + "55"}[t.bg]
    num = f'<div class="cond" style="right:40px;top:120px;font-size:560px;color:transparent;-webkit-text-stroke:4px {ghost};z-index:1">{esc(p["num"])}</div>' if p.get("num") else ""
    deco = diagonal("90%", "80%") if t.bg == "paper" else ""
    return f'''{deco}{num}<div class="c" style="justify-content:center">{kicker(t, p.get("kicker"))}
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, 128)}px;margin-top:30px">{t.md(title)}</div>
<div class="sub" style="color:{t.mut};margin-top:28px;max-width:860px">{esc(p.get("body", ""))}</div>{cta(t, p.get("cta"), "48px")}</div>'''


def t_teks(p, t, rnd):
    title = p["title"]
    m = p.get("mockup")
    mock = ""
    if m:
        mock = f'<div style="position:relative;margin-top:48px;height:420px">{browser(m, 60, 0, 760, 370, -3).replace("left:60px;top:0px;", "position:absolute;left:40px;top:0;")}</div>'
    deco = diagonal("90%", "80%") if t.bg == "paper" and not m else ""
    return f'''{deco}<div class="c" style="justify-content:center">{kicker(t, p.get("kicker"))}
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, p.get("size", 160))}px;margin-top:30px">{t.md(title)}</div>
<div class="sub" style="color:{t.mut};margin-top:28px;max-width:860px">{esc(p.get("sub", ""))}</div>{mock}{cta(t, p.get("cta"), "48px")}</div>'''


def t_fotoberita(p, t, rnd):
    """Poster berita berfoto: foto penuh di atas, label miring, judul di pita warna, ringkasan + sumber."""
    head = p["headline"]
    base = C["dark"] if t.bg == "dark" else (C["primary_dark"] if t.bg == "primary" else C["paper"])
    band_bg, band_fg = (C["ink"], "#fff") if t.bg == "primary" else (C["primary"], "#fff")
    band_md = T("dark" if t.bg == "primary" else "primary").md(head)
    sub_fg = t.mut if t.bg != "paper" else "#3F3F46"
    credit = f'<div class="mono" style="right:28px;top:520px;font-size:14px;letter-spacing:.08em;text-transform:none;font-weight:500;color:rgba(255,255,255,.7);writing-mode:vertical-rl;z-index:4">{esc(p["credit"])}</div>' if p.get("credit") else ""
    src = f'<div class="mono" style="font-size:18px;letter-spacing:.06em;text-transform:none;font-weight:500;color:{sub_fg};margin-top:22px;opacity:.85">Sumber: {esc(" · ".join(p["sources"]))}</div>' if p.get("sources") else ""
    bh = p.get("photo_height", 900)
    return f"""<div style="inset:0;background:{base};z-index:0"></div><div style="left:0;right:0;top:0;height:{bh}px;z-index:1">
<img src="{img(p["image"])}" style="width:100%;height:100%;object-fit:cover;object-position:{p.get("pos", "center")}">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 45%,{base} 100%)"></div>
<div style="position:absolute;inset:0;background:{C["primary"]};mix-blend-mode:color;opacity:.18"></div></div>
<div style="right:-90px;top:330px;width:420px;height:54px;background:{C["primary"]};transform:rotate(-24deg);z-index:2;opacity:.9"></div>
<div style="right:-40px;top:420px;width:260px;height:14px;background:{C["glow"]};transform:rotate(-24deg);z-index:2;opacity:.8"></div>
{credit}
<div class="c" style="top:auto;bottom:118px;z-index:6">
<div class="cond" style="align-self:flex-start;background:#fff;color:{C["primary"]};font-size:{p.get("banner_size", 64)}px;padding:12px 30px 6px;transform:skewX(-10deg) rotate(-3deg);box-shadow:0 18px 40px rgba(0,0,0,.35)">{esc(p.get("banner", "Breaking news"))}</div>
<div class="cond fit" style="width:calc(100% + 80px);margin-left:-80px;margin-top:26px;background:{band_bg};color:{band_fg};font-size:{fit(head, 880, 104)}px;line-height:1;padding:26px 40px 18px 80px;box-shadow:0 20px 50px rgba(0,0,0,.35)">{band_md}</div>
<div style="font-size:30px;line-height:1.42;color:{sub_fg};margin-top:30px">{esc(p.get("sub", ""))}</div>{src}</div>"""



# ---------- gaya foto (dari referensi poster: vintage, agency, pop, split, promo) ----------
GRAIN = "url(data:image/svg+xml;base64," + base64.b64encode(b"<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(#n)' opacity='.18'/></svg>").decode() + ")"


def photo(p, style="", mode="bw"):
    """Foto dengan perlakuan: bw (hitam putih), sepia (vintage), duo (duotone warna brand), none."""
    f = {"bw": "grayscale(1) contrast(1.12)", "sepia": "grayscale(1) sepia(.35) contrast(1.15) brightness(.98)",
         "duo": "grayscale(1) contrast(1.3) brightness(1.05)", "none": "none"}[mode]
    blend = ";mix-blend-mode:multiply" if mode == "duo" else ""
    im = f'<img src="{img(p["image"])}" style="width:100%;height:100%;object-fit:cover;object-position:{p.get("pos", "center")};filter:{f}{blend}">'
    if mode == "duo":  # terang -> glow, gelap -> ink: kontras dengan latar primary
        im = f'<div style="position:absolute;inset:0;background:{C["glow"]}">{im}<div style="position:absolute;inset:0;background:{C["ink"]};mix-blend-mode:lighten;opacity:.6"></div></div>'
    return f'<div style="{style};overflow:hidden">{im}</div>'


def t_vintage(p, t, rnd):
    """Editorial vintage: label kecil, judul besar berwarna, pita ornamen, foto sepia, kutipan samping."""
    pc, ink = C["primary"], C["ink"]
    br = "<br>"
    tags = f'<div class="mono" style="left:80px;top:160px;font-size:17px;color:#57534E;z-index:6">{esc(" / ".join(p.get("tags", [])))}</div>' if p.get("tags") else ""
    estd = f'<div class="mono" style="right:80px;top:150px;font-size:17px;line-height:1.3;text-align:right;color:#57534E;z-index:6">{esc(p["estd"]).replace(chr(10), br)}</div>' if p.get("estd") else ""
    title = p["title"]
    top = p.get("band_top", 560)
    band = f"repeating-linear-gradient(45deg,{pc} 0 7px,transparent 7px 14px),repeating-linear-gradient(-45deg,{pc} 0 7px,transparent 7px 14px)"
    quote = ""
    if p.get("quote"):
        quote = f'<div style="right:70px;top:{top + 100}px;width:270px;font-size:25px;line-height:1.35;font-style:italic;color:#fff;border-left:4px solid {C["glow"]};padding-left:18px;z-index:7;text-shadow:0 2px 12px rgba(0,0,0,.6)">{esc(p["quote"])}</div>'
    feet = ""
    for side, x in (("left", p.get("foot_left")), ("right", p.get("foot_right"))):
        if x:
            align = "text-align:right;" if side == "right" else ""
            feet += f'<div class="mono" style="{side}:80px;bottom:120px;width:400px;font-size:19px;line-height:1.4;color:#fff;{align}z-index:7">{esc(x).replace(chr(10), br)}</div>'
    paper = T("paper")
    return f"""<div style="inset:0;background-image:{GRAIN};z-index:30;pointer-events:none;mix-blend-mode:multiply"></div>
{tags}{estd}
<div style="left:80px;right:80px;top:205px;text-align:center;z-index:6">
<div class="mono" style="font-size:22px;letter-spacing:.4em;color:{ink}">{esc(p.get("eyebrow", ""))}</div>
<div class="cond fit" style="width:100%;font-size:{fit(title, 920, 230, .5)}px;color:{pc};margin-top:12px">{esc(title)}</div>
<div class="head" style="margin-top:14px;font-size:30px;letter-spacing:.02em;text-transform:uppercase;color:{ink}">{paper.md(p.get("sub", ""))}</div></div>
<div style="left:0;right:0;top:{top}px;height:34px;border-top:3px solid {ink};border-bottom:3px solid {ink};background:{band};opacity:.9;z-index:6"></div>
{photo(p, f"left:0;right:0;top:{top + 34}px;bottom:0;z-index:2", "sepia")}
<div style="left:0;right:0;bottom:0;height:420px;background:linear-gradient(transparent,rgba(0,0,0,.82));z-index:3"></div>
{quote}{feet}"""


def t_agency(p, t, rnd):
    """Agensi/jasa: orang di kanan (hitam putih + tint), judul campuran (isi, outline, tipis), kartu layanan, tombol kontak."""
    g = C["glow"]
    items = "".join(f'<div style="display:flex;gap:16px;align-items:center;font-size:28px;line-height:1.3;padding:7px 0"><i style="width:12px;height:12px;background:{g};transform:rotate(45deg);flex:none"></i>{esc(x)}</div>' for x in p.get("items", []))
    card = ""
    if items:
        card = (f'<div style="margin-top:44px;width:560px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.06);border-radius:22px;padding:26px 32px">'
                f'<div class="head" style="display:inline-block;font-size:26px;background:{g};color:{C["ink"]};padding:8px 18px;border-radius:10px;margin-bottom:12px">{esc(p.get("list_label", "Layanan kami"))}</div>{items}</div>')
    contact = f'<div class="mono" style="margin-top:22px;font-size:22px;color:{t.mut};text-transform:none;letter-spacing:.06em">{esc(p["contact"])}</div>' if p.get("contact") else ""
    outline = f'<div class="cond" style="font-size:{fit(p["outline"], 620, 130)}px;color:transparent;-webkit-text-stroke:3px #fff">{esc(p["outline"])}</div>' if p.get("outline") else ""
    return f"""<div style="right:-140px;top:120px;width:760px;height:760px;border-radius:50%;background:radial-gradient({C["primary"]},transparent 68%);opacity:.75;z-index:1"></div>
{photo(p, "left:400px;right:0;top:0;bottom:0;z-index:2;-webkit-mask-image:linear-gradient(90deg,transparent,#000 38%)", "bw")}
<div style="left:400px;right:0;top:0;bottom:0;background:{C["primary"]};mix-blend-mode:color;opacity:.35;z-index:3"></div>
<div style="left:0;right:0;bottom:0;height:260px;background:linear-gradient(transparent,{C["dark"]});z-index:4"></div>
<div class="c" style="right:440px;top:290px">
<div class="head" style="font-size:46px;font-weight:500">{t.md(p.get("pre", ""))}</div>
<div class="cond fit" style="width:640px;font-size:{fit(p["title"], 620, 150)}px;margin-top:8px">{t.md(p["title"])}</div>{outline}
<div class="head" style="font-size:64px;font-weight:400;font-style:italic;letter-spacing:-.02em">{esc(p.get("post", ""))}</div>
{card}{cta(t, p.get("cta"), "40px")}{contact}</div>"""


def t_pop(p, t, rnd):
    """Pop berani: foto duotone, lingkaran, teks outline berulang, setengah lingkaran, garis arsir, teks vertikal."""
    word, top, bottom = p["word"], p.get("top", ""), p.get("bottom", "")
    outl = "".join(f'<div class="cond" style="font-size:{fit(top, 900, 120)}px;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.7);text-align:center">{esc(top)}</div>' for _ in range(2)) if top else ""
    semis = "".join('<i style="display:block;width:46px;height:92px;border:4px solid #fff;border-left:none;border-radius:0 92px 92px 0;margin-right:10px"></i>' for _ in range(3))
    hatch = "".join('<i style="display:block;width:70px;height:4px;background:#fff;transform:rotate(-55deg);margin:10px 0"></i>' for _ in range(4))
    vert = f'<div class="cond" style="right:40px;top:420px;font-size:64px;writing-mode:vertical-rl;color:#fff;z-index:9">{esc(p["vertical"])}</div>' if p.get("vertical") else ""
    bsize = fit(bottom, 920, 160)
    return f"""<div style="left:0;right:0;top:150px;z-index:2">{outl}</div>
<div style="left:600px;top:330px;width:420px;height:420px;border-radius:50%;background:{C["glow"]};z-index:3"></div>
{photo(p, "left:110px;top:420px;width:760px;height:600px;z-index:4;box-shadow:0 30px 70px rgba(0,0,0,.35)", "duo")}
<div class="cond fit" style="left:60px;right:60px;top:310px;text-align:center;font-size:{fit(word, 960, 200)}px;color:#fff;z-index:6;text-shadow:0 8px 30px rgba(0,0,0,.25)">{t.md(word)}</div>
<div style="left:60px;top:880px;display:flex;z-index:7">{semis}</div>
<div style="left:880px;top:250px;display:flex;gap:6px;z-index:7">{hatch}</div>{vert}
<div class="cond fit" style="left:80px;right:80px;top:985px;font-size:{bsize}px;color:{C["ink"]};z-index:8">{esc(bottom)}</div>
<div style="left:80px;width:600px;top:{1000 + bsize}px;font-size:26px;line-height:1.4;color:#fff;z-index:8">{esc(p.get("sub", ""))}</div>"""


def t_split(p, t, rnd):
    """Bidang warna kiri + foto miring di kanan: kata kecil miring, judul besar, tombol, info kontak."""
    g = C["glow"]
    info = "".join(f'<div style="display:flex;gap:14px;align-items:center;font-size:24px;margin-top:12px;color:{t.mut}"><i style="width:14px;height:14px;border-radius:50%;border:3px solid {g};flex:none"></i>{esc(x)}</div>' for x in p.get("info", []))
    script_c = g if t.bg == "dark" else ("#fff" if t.bg == "primary" else C["primary"])
    btn = T("dark") if t.bg != "dark" else T("primary")
    return f"""{photo(p, "left:470px;right:0;top:0;bottom:0;z-index:2;clip-path:polygon(22% 0,100% 0,100% 100%,0 100%)", "none")}
<div style="left:470px;width:150px;top:0;bottom:0;background:{g};clip-path:polygon(70% 0,74% 0,4% 100%,0 100%);z-index:3"></div>
<div class="c" style="right:580px;top:320px">
<div class="head" style="font-size:58px;font-weight:500;font-style:italic;text-transform:lowercase;color:{script_c}">{esc(p.get("script", ""))}</div>
<div class="cond fit" style="width:420px;font-size:{fit(p["title"], 420, 190)}px;margin-top:4px">{t.md(p["title"])}</div>
<div style="font-size:28px;line-height:1.42;color:{t.mut};margin-top:28px">{esc(p.get("sub", ""))}</div>
{cta(btn, p.get("cta"), "40px")}<div style="margin-top:auto">{info}</div></div>"""


def blobs(rnd):
    """Latar promo: gelombang, bola gradasi, konfeti, dan pola titik dari warna brand."""
    pl, pd = C["primary_light"], C["primary_dark"]
    waves = "".join(f'<path d="M0 {y} C 270 {y - rnd.randint(80, 160)}, 540 {y + rnd.randint(80, 160)}, 1080 {y - rnd.randint(20, 90)} L1080 1350 L0 1350Z" fill="{c}" opacity="{o}"/>'
                    for y, c, o in ((380, pl, .45), (820, pd, .5), (1150, pl, .35)))
    conf = ""
    for _ in range(9):
        x, y = rnd.randint(60, 1000), rnd.randint(160, 1250)
        conf += f'<path d="M{x} {y} q 12 -18 24 0 t 24 0" stroke="{rnd.choice([C["glow"], "#fff"])}" stroke-width="5" fill="none" stroke-linecap="round" transform="rotate({rnd.randint(-60, 60)} {x} {y})"/>'
    dots = '<rect x="760" y="170" width="200" height="140" fill="url(#d)"/><rect x="60" y="640" width="160" height="120" fill="url(#d)"/>'
    return (f'<svg style="inset:0;z-index:1" width="1080" height="1350"><defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="3.2" fill="#fff" opacity=".55"/></pattern>'
            f'<radialGradient id="s" cx="35%" cy="30%"><stop offset="0" stop-color="{pl}"/><stop offset="1" stop-color="{pd}"/></radialGradient></defs>'
            f'{waves}<circle cx="980" cy="1000" r="120" fill="url(#s)"/><circle cx="90" cy="520" r="70" fill="url(#s)"/>{conf}{dots}</svg>')


def t_promo(p, t, rnd):
    """Promo produk: latar gelombang + konfeti, foto produk di lingkaran/kartu, stiker diskon."""
    circle = p.get("shape", "circle") == "circle"
    shape = "border-radius:50%;width:600px;height:600px;left:240px;top:430px" if circle else "border-radius:28px;width:640px;height:540px;left:220px;top:440px;transform:rotate(-3deg)"
    badge = ""
    if p.get("badge"):
        badge = (f'<div class="cond" style="left:660px;top:400px;width:250px;height:250px;border-radius:50%;background:{C["glow"]};color:{C["ink"]};display:grid;place-items:center;'
                 f'text-align:center;font-size:58px;line-height:.9;transform:rotate(12deg);z-index:8;box-shadow:0 18px 40px rgba(0,0,0,.25)"><span>{esc(p["badge"]).replace(chr(10), "<br>")}</span></div>')
    title = p["title"]
    return f"""{blobs(rnd)}
<div style="left:80px;right:80px;top:160px;text-align:center;z-index:5;display:flex;flex-direction:column;align-items:center">{kicker(t, p.get("kicker"))}
<div class="head" style="margin-top:22px;font-size:{fit(title, 900, 92, .55)}px;line-height:1;color:#fff">{t.md(title)}</div></div>
{photo(p, shape + ";z-index:6;border:10px solid #fff;box-shadow:0 30px 70px rgba(0,0,0,.3)", "none")}{badge}
<div style="left:120px;right:120px;top:1075px;text-align:center;z-index:7;display:flex;flex-direction:column;align-items:center">
<div style="font-size:28px;line-height:1.4;color:#fff">{esc(p.get("sub", ""))}</div>{cta(t, p.get("cta"), "22px").replace('class="cta" style="', 'class="cta" style="align-self:center;')}</div>"""

FITJS = """<script>document.fonts.ready.then(()=>document.querySelectorAll('.fit').forEach(e=>{let s=parseFloat(getComputedStyle(e).fontSize);e.style.whiteSpace='nowrap';while(e.scrollWidth>e.clientWidth+1&&s>24){s-=2;e.style.fontSize=s+'px'}}))</script>"""  # perkecil judul yang masih kepanjangan setelah font dimuat

TEMPLATES = {"vintage": t_vintage, "agency": t_agency, "pop": t_pop, "split": t_split, "promo": t_promo, "foto-berita": t_fotoberita, "ulang": t_ulang, "kertas": t_kertas, "berita": t_berita, "quote": t_quote, "spotlight": t_spotlight,
             "tebak": t_tebak, "pilih": t_pilih, "daftar": t_daftar, "harga": t_harga, "poin": t_poin, "teks": t_teks}
DEFAULT_BG = {"vintage": "paper", "agency": "dark", "pop": "primary", "split": "primary", "promo": "primary", "foto-berita": "dark", "ulang": "paper", "kertas": "primary", "berita": "dark", "quote": "dark", "spotlight": "paper", "tebak": "primary",
              "pilih": "paper", "daftar": "paper", "harga": "dark", "poin": "paper", "teks": "dark"}


def page_html(s, page, label, seed):
    kind = s["type"]
    t = T(s.get("bg", DEFAULT_BG[kind]))
    rnd = random.Random(seed)
    body = TEMPLATES[kind](s, t, rnd)
    foot_fg = "rgba(255,255,255,.85)" if (kind in ("spotlight", "vintage", "agency") or (t.bg == "paper" and kind in ("daftar", "poin", "teks") and "<div style=\"inset:0" in body)) else None
    return f'<div class="p" style="background:{t.css};color:{t.fg}">{body}{chrome(t, s.get("label", label), page, foot_fg)}</div>'


def shoot(browser_exe, html_doc, out_png, tmp):
    f = tmp / (out_png.parent.name + "-" + out_png.stem + ".html")
    f.write_text(html_doc, encoding="utf-8")
    prof = tmp / ("prof-" + f.stem)
    shot = f.with_suffix(".png")  # render di folder temp lalu salin (drive jaringan kadang lambat)
    r = subprocess.run([browser_exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--user-data-dir={prof}", "--virtual-time-budget=7000", "--window-size=1080,1350",
                        f"--screenshot={shot}", f.as_uri()], capture_output=True, text=True, timeout=120)
    if not shot.exists():
        raise RuntimeError(f"gagal render {out_png}: {r.stderr[-500:]}")
    shutil.copy(shot, out_png)


def sheet(browser_exe, images, out_png, tmp, cols, w, gap=4):
    h = int(w * 1.25)
    cells = "".join(f'<img src="{i.resolve().as_uri()}" style="width:{w}px;height:{h}px;object-fit:cover;display:block">' for i in images)
    rows = math.ceil(len(images) / cols)
    W, H = cols * w + (cols - 1) * gap, rows * h + (rows - 1) * gap
    f = tmp / (out_png.stem + ".html")
    f.write_text(f'<body style="margin:0;background:#fff"><div style="display:grid;grid-template-columns:repeat({cols},{w}px);gap:{gap}px">{cells}</div></body>', encoding="utf-8")
    subprocess.run([browser_exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--user-data-dir={tmp / 'prof-sheet'}", "--virtual-time-budget=3000", f"--window-size={W},{H}",
                    f"--screenshot={f.with_suffix('.png')}", f.as_uri()], check=True, capture_output=True, timeout=120)
    shutil.copy(f.with_suffix(".png"), out_png)


def main():
    global ASSETS
    ap = argparse.ArgumentParser()
    ap.add_argument("brand")
    ap.add_argument("feed")
    ap.add_argument("--only", default="")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    load_brand(a.brand)
    feed_path = Path(a.feed).resolve()
    feed = json.loads(feed_path.read_text(encoding="utf-8"))
    base = feed_path.parent
    ASSETS = base / feed.get("assets", ".")
    out = base / feed.get("out", ".")
    fonts = B["fonts"]["url"]
    exe = find_browser()
    head = f'<!doctype html><html><head><meta charset="utf-8"><link href="{fonts}" rel="stylesheet"><style>{css()}</style></head><body>'

    jobs = []
    for post in feed["posts"]:
        pid = post["id"]
        if post.get("keep") or (a.only and not pid.startswith(a.only)):
            continue
        d = out / pid
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"):  # hasil render lama; dibuat ulang dari feed
            old.unlink()
        if post.get("file"):
            shutil.copy(base / post["file"], d / "01.png")
            continue
        slides = post.get("slides") or [post]
        n = len(slides)
        for k, s in enumerate(slides, 1):
            page = f"{k:02d}/{n:02d}" if n > 1 else ""
            label = post.get("label", "")
            if n > 1 and k == 1 and not s.get("label"):
                label = "Geser →"
            jobs.append((head + page_html(s, page, label, zlib.crc32(pid.encode()) + k) + FITJS + "</body></html>", d / f"{k:02d}.png"))

    tmp = Path(tempfile.mkdtemp(prefix="igposter-"))
    try:
        with ThreadPoolExecutor(a.workers) as ex:
            for _ in ex.map(lambda j: shoot(exe, j[0], j[1], tmp), jobs):
                pass
        print(f"{len(jobs)} gambar dirender")
        covers = [out / p["id"] / "01.png" for p in reversed(feed["posts"]) if (out / p["id"] / "01.png").exists()]
        if feed.get("grid") and covers:
            g = base / feed["grid"]
            sheet(exe, covers, g, tmp, 3, 357)
            allimgs = [i for p in feed["posts"] for i in sorted((out / p["id"]).glob("*.png"))]
            sheet(exe, allimgs, g.with_name(g.stem + "-semua.png"), tmp, 6, 270)
            print(f"preview: {g}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
