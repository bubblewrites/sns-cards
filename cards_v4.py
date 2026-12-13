"""v4 carousel design (12/14 지수 캐러셀 편집 지침).

render_v2.py calls this when a post has "design": "v4". Same command as before:
    python3 render_v2.py post.json out/

Only a few card types, so the carousel reads as one piece instead of a new card-news template every slide:
  text    – 기본 본문형. Author's sentences, 35~75자 · 2~5줄 기준. [[강조]] and **굵게** allowed.
  scene   – 장면·강조형. One line of dialogue / the turning point / the opening hook, big on the theme colour.
            optional "small": one short line under it (e.g. who said it, or the next beat).
            optional "label": a tiny line above (use once at most, e.g. the original title on slide 1).
  image   – 지수's finished picture (cover or full illustration), fills the slide.
  sketch  – 지수's urban sketch + the sentence of that moment (0~2줄). 1~2 per post.

Layout rules (지침 9): no CLASS/DAILY tag, no profile icon, no series name, no per-slide 「title」 source.
Account name bottom-left and page number bottom-right in the same place on every slide.
Font size is fixed by type (지침 4: do not shrink text to fit — cut words instead). check_post.py flags slides that are too long.
Line breaks: 본문형은 한 줄 18자(공백 포함) 이하로 끊는다 — 넘으면 화면에서 저절로 줄이 바뀌어 의도한 끊어 읽기가 깨진다.
render_v2.py prints WRAP when a line wrapped on its own.
"""
import html
import re
from pathlib import Path

HANDLE = "@bubblewrites95"

# 테마 (지침 13). 첨부 지침의 테마 색이 오면 여기 값만 바꾸면 된다.
THEMES_V4 = {
    "life":  {"label": "인생연구",        "bg": "#EEF2F7", "accent": "#2F4F78", "ink": "#1E2733", "hl": "#CBDDF2"},
    "love":  {"label": "사랑의 기출문제",  "bg": "#F8EDEF", "accent": "#A9445C", "ink": "#3A262C", "hl": "#F3C6D1"},
    "class": {"label": "범생이의 교실",    "bg": "#EEF4EF", "accent": "#2F6B4C", "ink": "#1F2E26", "hl": "#C9E4D2"},
}
LEGACY = {"daily": "life", "edu": "class"}

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1350px; overflow:hidden; }
body { font-family:'Noto Serif CJK KR', serif; background:var(--bg); color:var(--ink); word-break:keep-all;
       position:relative; }
.foot { position:absolute; left:92px; right:92px; bottom:60px; display:flex; justify-content:space-between;
        font-family:'Noto Sans CJK KR',sans-serif; font-size:24px; letter-spacing:.02em; color:var(--ink); opacity:.5; }
.wrap { position:absolute; left:92px; right:92px; top:110px; bottom:150px; display:flex; flex-direction:column;
        justify-content:center; }
.pre { white-space:pre-line; }
/* 기본 본문형 */
.body { font-size:var(--fs); line-height:1.78; font-weight:500; }
.body b { font-weight:700; }
.hl { background:linear-gradient(transparent 55%, var(--hl) 55%, var(--hl) 94%, transparent 94%); font-weight:700; }
.body p + p { margin-top:calc(var(--fs) * .9); }
/* 장면·강조형 */
body.scene { background:var(--accent); color:#fff; }
body.scene .foot { color:#fff; opacity:.65; }
.label { font-family:'Noto Sans CJK KR',sans-serif; font-size:28px; letter-spacing:.03em; opacity:.8; margin-bottom:44px; }
.big { font-size:var(--fs); line-height:1.58; font-weight:700; }
.small { margin-top:48px; font-size:38px; line-height:1.7; font-weight:500; opacity:.88; }
/* 그림 */
body.image { background:#fff; }
body.image img.full { position:absolute; inset:0; width:1080px; height:1350px; object-fit:cover; }
body.image .foot { color:#fff; opacity:.9; text-shadow:0 1px 6px rgba(0,0,0,.45); }
/* 스케치 */
body.sketch .wrap { top:96px; justify-content:flex-start; align-items:center; }
.frame { background:#fff; padding:16px; box-shadow:0 10px 30px rgba(0,0,0,.10); }
.frame img { display:block; max-width:856px; max-height:var(--imgh); width:auto; height:auto; }
.sk { margin-top:56px; width:100%; text-align:center; font-size:var(--fs); line-height:1.72; font-weight:600; }
"""


def _esc(s):
    return html.escape(s)


def _rich(s):
    s = _esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[\[(.+?)\]\]", r'<span class="hl">\1</span>', s, flags=re.S)


def _plain_len(s):
    """글자 수(공백 포함, 줄바꿈·강조 표시 제외) — 지침 4의 기준."""
    return len(re.sub(r"\*\*|\[\[|\]\]", "", s).replace("\n", ""))


def _fs(kind, text):
    n = _plain_len(text)
    if kind == "text":
        return 50                             # 고정. 90자 넘으면 check_post.py가 경고 → 문장을 덜어낸다(글씨 줄이기 금지)
    if kind == "scene":
        return 66 if n <= 30 else 58
    if kind == "sketch":
        return 44 if n <= 50 else 40
    return 50


def theme_of(post):
    key = post.get("theme") or post.get("category", "life")
    return THEMES_V4[LEGACY.get(key, key)]


def render_card(post, i, card, n):
    t = theme_of(post)
    k = card["type"]
    text = card.get("text", "")
    foot = f'<div class="foot"><span>{HANDLE}</span><span>{i + 1}/{n}</span></div>'
    cls, inner, fs = k, "", 50
    if k == "text":
        fs = _fs("text", text)
        paras = "".join(f"<p class='pre'>{_rich(p)}</p>" for p in text.split("\n\n"))
        inner = f'<div class="wrap"><div class="body">{paras}</div></div>'
    elif k == "scene":
        fs = _fs("scene", text)
        label = f'<div class="label">{_esc(card["label"])}</div>' if card.get("label") else ""
        small = f'<div class="small pre">{_rich(card["small"])}</div>' if card.get("small") else ""
        inner = f'<div class="wrap">{label}<div class="big pre">{_rich(text)}</div>{small}</div>'
    elif k == "image":
        img = (Path(card["image"]).resolve()).as_uri()
        inner = f'<img class="full" src="{img}">'
        if card.get("footer") is False:
            foot = ""
    elif k == "sketch":
        fs = _fs("sketch", text)
        img = (Path(card["image"]).resolve()).as_uri()
        lines = text.count("\n") + 1
        imgh = 1350 - 96 - 150 - 32 - 56 - int(lines * fs * 1.72) - 10
        inner = (f'<style>:root{{--imgh:{imgh}px}}</style><div class="wrap"><div class="frame"><img src="{img}"></div>'
                 f'<div class="sk pre">{_rich(text)}</div></div>')
    else:
        raise ValueError(f"v4 design has no card type '{k}' (text / scene / image / sketch)")
    css_vars = f"--bg:{t['bg']};--accent:{t['accent']};--ink:{t['ink']};--hl:{t['hl']};--fs:{fs}px;"
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>:root{{{css_vars}}}{CSS}</style></head>'
            f'<body class="{cls}">{inner}{foot}</body></html>')
