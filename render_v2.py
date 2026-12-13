"""Card renderer v2 (posts with "design": "v4" use cards_v4.py — 12/14 지침): multiple card formats for Instagram carousels (1080x1350).

Card types (each card dict has "type"):
  cover     – accent background, big hook line, series/title under it
  quote     – serif quote with hand-placed line breaks (\n), quotation mark
  insight   – accent background, the essay's key insight, large
  capture   – "reading screenshot" of a longer passage; **bold** spans kept from the original
  highlight – book-page paragraph with one [[highlighted]] sentence
  bubbles   – chat bubbles (list "lines") + optional narration "text" below and "lead" above
  sketch    – urban sketch image ("image" path) + quote below
  cta       – closing card pointing to the full essay
"""
import html
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).parent

# CTA pill icons drawn to match Instagram's own outline buttons under a post
_SV = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
ICON_SAVE = f'<svg {_SV}><path d="M19 21 12 15.5 5 21V3h14z"/></svg>'
ICON_SEND = f'<svg {_SV}><path d="M22 3 9.2 10.1"/><path d="M22 3 2.5 9.4l6.7 0.7 3.3 10.6z"/></svg>'
HANDLE = "@bubblewrites95"
AUTHOR = "버블버블"

THEMES = {
    "love":  {"name": "LOVE",  "bg": "#F7E4E7", "accent": "#C4536C", "ink": "#3B2A2F", "soft": "#E9C3CB", "hl": "#F2B8C4"},
    "edu":   {"name": "CLASS", "bg": "#E3EEE6", "accent": "#3B7856", "ink": "#22332A", "soft": "#BFD8C7", "hl": "#B9DDC4"},
    "daily": {"name": "DAILY", "bg": "#E2EAF4", "accent": "#3A6599", "ink": "#1F2B3A", "soft": "#BFD0E6", "hl": "#BCD3F0"},
}

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1350px; overflow:hidden; }
body { font-family:'Noto Serif CJK KR', serif; background:var(--bg); color:var(--ink);
       display:flex; flex-direction:column; padding:96px 104px 84px; word-break:keep-all; }
.sans { font-family:'Noto Sans CJK KR', sans-serif; }
.top { display:flex; justify-content:space-between; align-items:center; font-family:'Noto Sans CJK KR',sans-serif;
       font-size:26px; letter-spacing:.08em; color:var(--accent); }
.top .tag { font-weight:700; }
.main { flex:1; display:flex; flex-direction:column; justify-content:center; }
.bottom { display:flex; justify-content:space-between; font-family:'Noto Sans CJK KR',sans-serif; font-size:24px; opacity:.6; }
.rule { width:72px; height:4px; background:var(--accent); margin:52px 0 26px; }
.src { font-family:'Noto Sans CJK KR',sans-serif; font-size:27px; line-height:1.6; opacity:.75; }
.pre { white-space:pre-line; }

/* cover / insight */
body.solid { background:var(--accent); color:#fff; }
body.solid .top, body.solid .bottom { color:#fff; }
body.solid .rule { background:#fff; }
body.solid .src { color:#fff; opacity:.9; }
.big { font-size:var(--fs); line-height:1.55; font-weight:700; }
.swipe { margin-top:40px; font-family:'Noto Sans CJK KR',sans-serif; font-size:26px; opacity:.85; }
.kicker { font-family:'Noto Sans CJK KR',sans-serif; font-size:28px; letter-spacing:.04em; opacity:.85; margin-bottom:36px; }
/* insight lead line: 12/04 지수 — almost the size of the main text (it was too small to read) */
.kicker.lead-big { font-family:inherit; font-size:calc(var(--fs) * .72); line-height:1.5; letter-spacing:0; font-weight:500; opacity:.92; margin-bottom:44px; }

/* quote */
.mark { font-size:150px; line-height:.6; color:var(--soft); height:70px; }
.q { font-size:var(--fs); line-height:1.8; font-weight:600; }

/* capture */
body.capture { background:#FFFFFF; padding:0; }
.cap-head { display:flex; align-items:center; gap:22px; padding:70px 88px 0; font-family:'Noto Sans CJK KR',sans-serif; }
.avatar { width:68px; height:68px; border-radius:50%; background:var(--accent); color:#fff; display:flex;
          align-items:center; justify-content:center; font-size:30px; font-weight:700; }
.who b { display:block; font-size:30px; }
.who span { font-size:24px; color:#888; }
.cap-title { padding:48px 88px 0; font-family:'Noto Sans CJK KR',sans-serif; font-size:44px; font-weight:700; line-height:1.4; }
.cap-sub { padding:12px 88px 0; font-family:'Noto Sans CJK KR',sans-serif; font-size:28px; color:#8a8a8a; }
.cap-line { margin:40px 88px 0; height:2px; background:#eee; }
.cap-body { flex:1; padding:40px 88px 0; font-family:'Noto Sans CJK KR',sans-serif; font-size:var(--fs);
            line-height:1.95; color:#333; overflow:hidden; }
.cap-body p { margin-bottom:30px; }
.cap-body b { color:#111; font-weight:700; }
.cap-foot { padding:0 88px 64px; display:flex; justify-content:space-between; font-family:'Noto Sans CJK KR',sans-serif;
            font-size:24px; color:#aaa; }

/* highlight */
body.paper { background:#FBF8F1; }
.page-head { font-family:'Noto Sans CJK KR',sans-serif; font-size:24px; color:#9a948a; display:flex; justify-content:space-between; }
.para { font-size:var(--fs); line-height:2.0; color:#3a3631; white-space:pre-line; }
.hl { background:linear-gradient(transparent 52%, var(--hl) 52%, var(--hl) 92%, transparent 92%); font-weight:700; color:#1d1b18; }

/* bubbles */
.bubbles { display:flex; flex-direction:column; gap:26px; margin-bottom:64px; }
.bub { align-self:flex-end; max-width:78%; background:var(--accent); color:#fff; font-family:'Noto Sans CJK KR',sans-serif;
       font-size:42px; padding:24px 36px; white-space:pre-line; border-radius:40px 40px 10px 40px; }
.bub:nth-child(2) { margin-right:24px; } .bub:nth-child(3) { margin-right:48px; }
/* the other person's bubble sits on the left (12/04 지수) */
.bub.left { align-self:flex-start; margin-right:0 !important; background:#fff; color:var(--ink); border:3px solid var(--soft);
            border-radius:40px 40px 40px 10px; }
.narr { font-size:var(--fs); line-height:1.85; font-weight:600; }
.narr.lead { margin-bottom:56px; }

/* sketch */
body.sketch { background:#F6F2EA; padding:70px 72px 64px; align-items:center; }
.frame { background:#fff; padding:18px; box-shadow:0 12px 34px rgba(0,0,0,.10); display:inline-block; }
.frame img { display:block; max-width:900px; max-height:var(--imgh); width:auto; height:auto; }
.sk-q { margin-top:52px; width:100%; text-align:center; font-size:var(--fs); line-height:1.7; font-weight:600; color:#2d2a26; }
.sk-src { width:100%; text-align:center; padding-top:18px; }
body.sketch .bottom { width:100%; }

/* cta */
.cta-t { font-size:56px; line-height:1.5; font-weight:700; }
.cta-s { margin-top:40px; font-family:'Noto Sans CJK KR',sans-serif; font-size:32px; line-height:1.8; opacity:.85; }
.pills { display:flex; gap:20px; margin-top:56px; flex-wrap:wrap; }
.pill { display:inline-flex; align-items:center; gap:14px; padding:20px 40px; border:3px solid #fff; border-radius:60px;
        font-family:'Noto Sans CJK KR',sans-serif; font-size:30px; }
.pill svg { width:36px; height:36px; flex:none; }
/* cover with character (card["character"]) */
body.has-char { position:relative; }
body.has-char .main { justify-content:flex-start; padding-top:70px; position:relative; z-index:2; }
body.has-char .src, body.has-char .swipe { max-width:470px; }
.char-wrap { position:absolute; right:60px; bottom:150px; z-index:1; display:flex; align-items:flex-end; justify-content:center; }
.char-halo { position:absolute; left:50%; bottom:6%; transform:translateX(-50%); width:var(--halo,118%); aspect-ratio:1/1; border-radius:50%; }
body.solid .char-halo { background:rgba(255,255,255,.16); }
body.light .char-halo { background:var(--soft); opacity:.55; }
.char-wrap img { position:relative; display:block; height:var(--ch); width:auto; }
/* cover with a drawn scene (card["scene"]) — 12/03 reference: text on top, situation drawing below */
body.has-scene .main { justify-content:flex-start; padding-top:40px; position:relative; z-index:2; }
.scene-img { position:absolute; left:0; bottom:var(--sb,100px); width:1080px; height:auto; z-index:1; }
/* light cover variant */
body.light { background:var(--bg); color:var(--ink); }
body.light .big { color:var(--ink); }
body.light .rule { background:var(--accent); }
body.light .src { color:var(--ink); }
body.light .swipe { color:var(--accent); opacity:1; font-weight:700; }
"""


def fs_for(text: str, kind: str) -> int:
    n = len(re.sub(r"\s|\*|\[|\]", "", text))
    table = {
        "cover":   [(16, 84), (30, 74), (999, 64)],
        "insight": [(20, 76), (40, 66), (999, 58)],
        "quote":   [(30, 64), (55, 56), (80, 50), (999, 46)],
        "capture": [(200, 39), (320, 35), (420, 32), (999, 29)],
        "highlight": [(120, 42), (200, 38), (999, 34)],
        "bubbles": [(40, 44), (999, 40)],
        "sketch":  [(30, 44), (60, 38), (999, 34)],
    }[kind]
    for limit, size in table:
        if n <= limit:
            return size
    return table[-1][1]


def esc(s: str) -> str:
    return html.escape(s)


def rich(s: str) -> str:
    """escape, then **bold** and [[highlight]]."""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="hl">\1</span>', s)
    return s


def top(t, i, n):
    return f'<div class="top"><span class="tag">{t["name"]}</span><span>{i + 1} / {n}</span></div>'


def bottom():
    return f'<div class="bottom"><span>{HANDLE}</span><span>brunch · {AUTHOR}</span></div>'


def render_card(post, i, card, n):
    t = THEMES[post["category"]]
    k = card["type"]
    series, title = esc(post["series"]), esc(post["title"])
    text = card.get("text", "")
    cls, inner = "", ""

    if k == "cover":
        cls = "solid"
        sub = f"『{series}』" + (f"<br>「{title}」" if title != series else "")
        inner = f"""<div class="main"><div class="big pre">{esc(text)}</div><div class="rule"></div>
                    <div class="src">{sub}</div><div class="swipe">넘겨서 읽기 →</div></div>"""
        fs = round(fs_for(text, "cover") * card.get("font_scale", 1))
        sc = card.get("scene")
        if sc:
            cls = "light has-scene"
            inner = f"""<div class="main"><div class="big pre">{esc(text)}</div>
                    <div class="src" style="margin-top:28px">『{series}』{'<br>「' + title + '」' if title != series else ''}</div></div>
                    <img class="scene-img" style="--sb:{sc.get('bottom', 100)}px" src="{Path(sc['image']).resolve().as_uri()}">"""
        ch = card.get("character")
        if ch:
            light = card.get("style") == "light"
            cls = ("light" if light else "solid") + " has-char"
            img = Path(ch["image"]).resolve().as_uri()
            inner += (f'<div class="char-wrap" style="--ch:{ch.get("height", 520)}px;right:{ch.get("right", 60)}px;--halo:{ch.get("halo", "118%")}">'
                      f'<div class="char-halo"></div><img src="{img}"></div>')
    elif k == "insight":
        cls = "solid"
        kicker = esc(card.get("kicker", "")).replace("\n", "<br>")
        inner = f"""<div class="main">{f'<div class="kicker lead-big">{kicker}</div>' if kicker else ''}
                    <div class="big pre">{esc(text)}</div></div>"""
        fs = fs_for(text, "insight")
    elif k == "quote":
        inner = f"""<div class="main"><div class="mark">“</div><div class="q pre">{esc(text)}</div>
                    <div class="rule"></div><div class="src">「{title}」</div></div>"""
        fs = fs_for(text, "quote")
    elif k == "capture":
        cls = "capture"
        paras = "".join(f"<p>{rich(p)}</p>" for p in text.split("\n\n"))
        head_title = card.get("show_title", True)
        fs = fs_for(text, "capture")
        css_vars = f"--bg:#fff;--accent:{t['accent']};--ink:{t['ink']};--soft:{t['soft']};--hl:{t['hl']};--fs:{fs}px;"
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>:root{{{css_vars}}}{CSS}</style></head>
        <body class="capture">
          <div class="cap-head"><div class="avatar">버</div><div class="who"><b>{AUTHOR}</b><span>{esc(post.get('date',''))}</span></div></div>
          {f'<div class="cap-title">{esc(card.get("title", post["title"]))}</div><div class="cap-sub">{esc(post.get("subtitle",""))}</div>' if head_title else ''}
          <div class="cap-line"></div>
          <div class="cap-body">{paras}</div>
          <div class="cap-foot"><span>{HANDLE}</span><span>{i + 1} / {n}</span></div>
        </body></html>"""
    elif k == "highlight":
        cls = "paper"
        inner = f"""<div class="main"><div class="para">{rich(text)}</div>
                    <div class="rule"></div><div class="src">「{title}」</div></div>"""
        fs = fs_for(text, "highlight")
        return wrap(t, cls, fs, f'<div class="page-head"><span>{series}</span><span>{i + 1} / {n}</span></div>{inner}{bottom()}')
    elif k == "bubbles":
        sides = card.get("sides", [])
        bubs = "".join(f'<div class="bub{" left" if j < len(sides) and sides[j] == "left" else ""}">{esc(l)}</div>' for j, l in enumerate(card["lines"]))
        lead = card.get("lead", "")
        lead_html = f'<div class="narr lead pre">{esc(lead)}</div>' if lead else ""
        inner = f"""<div class="main">{lead_html}<div class="bubbles">{bubs}</div><div class="narr pre">{esc(text)}</div></div>"""
        fs = fs_for(text, "bubbles")
    elif k == "sketch":
        cls = "sketch"
        img = Path(card["image"]).resolve().as_uri()
        fs = fs_for(text, "sketch")
        lines = text.count("\n") + 1
        imgh = 1350 - 70 - 64 - 36 - 52 - 18 - 60 - int(lines * fs * 1.7) - 40
        return wrap(t, cls, fs, f"""<style>:root{{--imgh:{imgh}px}}</style><div class="frame"><img src="{img}"></div>
              <div class="sk-q pre">{esc(text)}</div><div class="src sk-src">「{title}」</div>
              <div style="flex:1"></div>{bottom()}""")
    elif k == "placeholder":
        # empty slot for 지수's drawn cover: shows the planned cover sentence so she can draw around it
        inner = f"""<div class="main" style="border:6px dashed var(--accent);border-radius:36px;padding:70px 64px;justify-content:center">
          <div class="kicker" style="color:var(--accent);opacity:1;font-weight:700">{esc(card.get('label', '표지 그림 자리 — 지수 님이 채워 주세요'))}</div>
          <div class="big pre" style="color:var(--ink)">{esc(text)}</div>
          <div class="src" style="margin-top:40px;color:var(--ink)">{esc(card.get('note', ''))}</div></div>"""
        fs = round(fs_for(text, "cover") * 0.85 * card.get("font_scale", 1))
        cls = "light"
    elif k == "image":
        # a finished picture supplied by 지수 (e.g. her drawn cover) — fill the card, keep aspect, no overlay
        img = Path(card["image"]).resolve().as_uri()
        return f"""<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;width:1080px;height:1350px;overflow:hidden;background:#fff}}
        img{{width:1080px;height:1350px;object-fit:cover;display:block}}</style></head><body><img src="{img}"></body></html>"""
    elif k == "cta":
        cls = "solid"
        inner = f"""<div class="main"><div class="cta-t pre">{esc(card.get('text', '이 문장이 필요한\n누군가에게 보내 주세요'))}</div>
                    <div class="cta-s">『{series}』{'<br>「' + title + '」' if title != series else ''}<br>전체 글은 프로필 링크에서</div>
                    <div class="pills"><span class="pill">{ICON_SAVE}저장해 두기</span><span class="pill">{ICON_SEND}친구에게 보내기</span></div></div>"""
        fs = 40
    else:
        raise ValueError(k)
    return wrap(t, cls, fs, top(t, i, n) + inner + bottom())


def wrap(t, cls, fs, body):
    css_vars = f"--bg:{t['bg']};--accent:{t['accent']};--ink:{t['ink']};--soft:{t['soft']};--hl:{t['hl']};--fs:{fs}px;"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>:root{{{css_vars}}}{CSS}</style></head>
    <body class="{cls}">{body}</body></html>"""


def main(path, outdir):
    posts = json.loads(Path(path).read_text(encoding="utf-8"))
    out = Path(outdir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        page = b.new_page(viewport={"width": 1080, "height": 1350})
        for post in posts:
            n = len(post["cards"])
            v4 = post.get("design") == "v4"   # 12/14 지침: 본문형·장면형 중심 디자인 (cards_v4.py)
            if v4:
                import cards_v4
            for i, card in enumerate(post["cards"]):
                tmp = out / "_tmp.html"
                html_ = cards_v4.render_card(post, i, card, n) if v4 else render_card(post, i, card, n)
                tmp.write_text(html_, encoding="utf-8")
                page.goto(tmp.as_uri())
                page.wait_for_timeout(200)
                f = out / f"{post['id']}-{i + 1}.jpg"
                page.screenshot(path=str(f), type="jpeg", quality=92)
                # overflow check for long-text cards
                over = page.evaluate("""() => { const e=document.querySelector('.cap-body') || document.querySelector('.wrap');
                    return e ? e.scrollHeight > e.clientHeight + 2 : false; }""")
                wrap = page.evaluate("""() => [...document.querySelectorAll('.wrap .pre')].some(e => {
                    const lh = parseFloat(getComputedStyle(e).lineHeight);
                    return Math.round(e.getBoundingClientRect().height / lh) > e.innerText.split('\\n').length; })""") if v4 else False
                print(f, "OVERFLOW" if over else "", "WRAP(저절로 줄바뀜 — 줄을 더 짧게 끊기)" if wrap else "")
            (out / "_tmp.html").unlink(missing_ok=True)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
