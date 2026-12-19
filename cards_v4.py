"""v4 carousel design (12/14 지수 캐러셀 편집 지침).

render_v2.py calls this when a post has "design": "v4". Same command as before:
    python3 render_v2.py post.json out/

Only a few card types, so the carousel reads as one piece instead of a new card-news template every slide:
  text    – 기본 본문형. Author's sentences, 35~75자 · 2~5줄 기준. [[강조]] and **굵게** allowed.
  scene   – 장면·강조형. One line of dialogue / the turning point / the opening hook, big on the theme colour.
            optional "small": one short line under it (e.g. who said it, or the next beat).
            optional "label": a tiny line above (use once at most, e.g. the original title on slide 1).
  image   – 지수's finished picture (cover or full illustration), fills the slide.
  sketch  – 지수's urban sketch + the sentence of that moment (0~3줄). See GUIDE ★★ [8] for how many.
  cover   – 표지 초안(12/14 지수 결정(2) [8]): 큰 제목(또는 실제 대사·첫 문장) + 범생이 삽화 자리.
            "text" 큰 글씨, optional "label"(연재명·편 번호), "small"(맥락 한 줄), "image"(삽화, 없으면 그림 자리),
            "brief"(지수에게 보낼 삽화 설명). 지수가 글씨까지 넣은 완성 표지를 주면 image 카드로 바꾼다.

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

# 테마 (12/14 지수 결정 — GUIDE ★절 표와 같게 유지 '앞으로의 세 가지 테마 디자인')
#   bg = 기본 배경, point = 포인트, title = 제목색(지수가 이름으로 준 색 → 값은 제가 고름), ink = 본문 글자
#   공통 아이보리 #FAF7EF. 배경은 테마 대표색 중심이되 매번 같은 색일 필요는 없다 → 카드별 "bg": "theme" | "ivory" | "night" | "wine"
IVORY = "#FAF7EF"
THEMES_V4 = {
    "life":  {"label": "인생연구",       "mark": "line",  "bg": "#E4EFF7", "point": "#577D9F", "title": "#1F3550", "ink": "#24364F"},  # 소라색 · 짙은 남색
    "love":  {"label": "사랑의 기출문제", "mark": "line",  "bg": "#FAECEC", "point": "#B65F70", "title": "#5B2333", "ink": "#46262F"},  # 밀크 핑크 · 다크 버건디
    "class": {"label": "범생이의 교실",   "mark": "board", "bg": "#E5EEE4", "point": "#32634E", "title": "#2C4A3B", "ink": "#26392F"},  # 세이지 그린 · 칠판 녹색
}
# 예외 배경: night = 인생연구 밤 분위기 글(〈오늘 밤은 그냥 자도 돼〉처럼 짙은 남색 유지), wine = 사랑의 기출문제 무대·벨벳(〈줄리엣은 잠수 중〉, 부드러운 와인색)
VARIANTS = {"night": {"bg": "#22324B", "fg": IVORY}, "wine": {"bg": "#7D4352", "fg": IVORY}}
LEGACY = {"daily": "life", "edu": "class"}

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1350px; overflow:hidden; }
body { font-family:'Noto Serif CJK KR', serif; background:var(--bg); color:var(--ink); word-break:keep-all;
       position:relative; }
body.on-ivory { background:var(--ivory); }
body.on-dark { background:var(--dark); color:var(--light); }
.foot { position:absolute; left:92px; right:92px; bottom:60px; display:flex; justify-content:space-between;
        font-family:'Noto Sans CJK KR',sans-serif; font-size:24px; letter-spacing:.02em; color:var(--ink); opacity:.5; }
body.on-dark .foot, body.scene:not(.on-ivory) .foot { color:#fff; opacity:.6; }
.wrap { position:absolute; left:92px; right:92px; top:110px; bottom:150px; display:flex; flex-direction:column;
        justify-content:center; }
.pre { white-space:pre-line; }
/* 시리즈 표시: 인생연구·사랑 = 작은 글자와 밑줄 / 교실 = 축소된 교실 문패 (첫 장에만) */
.mark { position:absolute; left:92px; top:84px; font-family:'Noto Sans CJK KR',sans-serif; font-size:26px; font-weight:700; }
.mark.line { color:var(--title); padding-bottom:6px; border-bottom:3px solid var(--point); letter-spacing:.04em; }
.mark.board { color:#F4F1E4; background:var(--title); border:5px solid #B98A55; border-radius:10px; padding:8px 22px;
              font-size:24px; letter-spacing:.06em; box-shadow:0 3px 0 rgba(0,0,0,.12); }
body.scene:not(.on-ivory) .mark.line, body.on-dark .mark.line { color:#fff; border-color:rgba(255,255,255,.75); }
/* 기본 본문형 */
.body { font-size:var(--fs); line-height:1.78; font-weight:500; }
.body b { font-weight:700; color:var(--title); }
body.on-dark .body b { color:var(--light); }
.hl { background:linear-gradient(transparent 56%, var(--hl) 56%, var(--hl) 94%, transparent 94%); font-weight:700; color:var(--title); }
body.on-dark .hl { color:var(--light); }
.body p + p { margin-top:calc(var(--fs) * .9); }
/* 장면·강조형: 기본은 포인트색 바탕에 흰 글씨, "bg":"ivory"면 아이보리 바탕에 제목색 */
body.scene { background:var(--point); color:#fff; }
body.scene.on-ivory { background:var(--ivory); color:var(--title); }
body.scene.on-dark { background:var(--dark); color:var(--light); }
/* 12/19 지수: 장면형의 윗줄(label)과 아랫줄(small) 글씨체를 통일 — 둘 다 본문과 같은 명조(serif) */
.label { font-family:'Noto Serif CJK KR',serif; font-size:36px; line-height:1.6; font-weight:500; white-space:pre-line; opacity:.9; margin-bottom:44px; }
.big { font-size:var(--fs); line-height:1.58; font-weight:700; }
body.scene.on-ivory .big::after { content:""; display:block; width:72px; height:5px; background:var(--point); margin-top:44px; }
.small { margin-top:48px; font-size:38px; line-height:1.7; font-weight:500; opacity:.9; }
/* 표지 초안: 큰 제목 + 범생이 삽화 자리 (프로필 그리드에서도 읽히는 크기) */
body.cover { background:var(--ivory); color:var(--title); }
body.cover.on-theme { background:var(--bg); }
body.cover .wrap { top:150px; bottom:120px; justify-content:flex-start; }
body.cover .label { color:var(--point); opacity:1; margin-bottom:26px; font-weight:700; }
body.cover .big { font-size:var(--fs); line-height:1.36; letter-spacing:-.01em; }
body.cover .small { margin-top:26px; font-size:36px; line-height:1.55; color:var(--ink); opacity:.85; }
body.cover .art { margin-top:40px; flex:1; min-height:0; border-radius:18px; overflow:hidden; background:#fff;
                  box-shadow:0 2px 14px rgba(0,0,0,.06); display:flex; align-items:center; justify-content:center; }
body.cover .art img { width:100%; height:100%; object-fit:cover; }
/* 그림 */
body.image { background:#fff; }
body.image img.full { position:absolute; inset:0; width:1080px; height:1350px; object-fit:cover; }
body.image .foot { color:#fff; opacity:.9; text-shadow:0 1px 6px rgba(0,0,0,.45); }
/* 스케치: 기본 아이보리 바탕 */
body.sketch { background:var(--ivory); }
body.sketch.on-theme { background:var(--bg); }
body.sketch.on-dark { background:var(--dark); }
body.sketch .wrap { top:96px; justify-content:flex-start; align-items:center; }
.frame { background:#fff; padding:16px; box-shadow:0 10px 30px rgba(0,0,0,.10); }
.frame img { display:block; max-width:856px; max-height:var(--imgh); width:auto; height:auto; }
.sk { margin-top:56px; width:100%; text-align:center; font-size:var(--fs); line-height:1.72; font-weight:600; color:var(--title); }
body.on-dark .sk { color:var(--light); }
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


def _hex_rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"


def render_card(post, i, card, n):
    t = theme_of(post)
    k = card["type"]
    text = card.get("text", "")
    bg = card.get("bg", "theme")          # theme | ivory | night | wine
    foot = f'<div class="foot"><span>{HANDLE}</span><span>{i + 1}/{n}</span></div>'
    # 시리즈 표시는 첫 장에만(그림 장 제외). "mark": false로 끄고, 다른 장에서 "mark": true로 켤 수 있다.
    show_mark = card.get("mark", i == 0 and k in ("text", "scene") and post.get("series_mark", True))
    mark = f'<div class="mark {t["mark"]}">{_esc(t["label"])}</div>' if show_mark else ""
    classes = [k]
    if bg == "ivory":
        classes.append("on-ivory")
    elif bg in VARIANTS:
        classes.append("on-dark")
    elif k in ("sketch", "cover") and bg == "theme" and card.get("bg"):
        classes.append("on-theme")
    fs = 50
    if k == "text":
        fs = _fs("text", text)
        paras = "".join(f"<p class='pre'>{_rich(p)}</p>" for p in text.split("\n\n"))
        inner = f'{mark}<div class="wrap"><div class="body">{paras}</div></div>'
    elif k == "scene":
        fs = _fs("scene", text)
        label = f'<div class="label">{_esc(card["label"])}</div>' if card.get("label") else ""
        small = f'<div class="small pre">{_rich(card["small"])}</div>' if card.get("small") else ""
        inner = f'{mark}<div class="wrap">{label}<div class="big pre">{_rich(text)}</div>{small}</div>'
    elif k == "cover":
        n = _plain_len(text)
        fs = 84 if n <= 14 else 74 if n <= 24 else 64
        img = (Path(card.get("image", "art/sketch-placeholder.png")).resolve()).as_uri()
        label = f'<div class="label">{_esc(card["label"])}</div>' if card.get("label") else ""
        small = f'<div class="small pre">{_rich(card["small"])}</div>' if card.get("small") else ""
        mk = f'<div class="mark {t["mark"]}">{_esc(t["label"])}</div>' if card.get("mark", True) else ""
        inner = f'{mk}<div class="wrap">{label}<div class="big pre">{_rich(text)}</div>{small}<div class="art"><img src="{img}"></div></div>'
    elif k == "image":
        img = (Path(card["image"]).resolve()).as_uri()
        inner = f'<img class="full" src="{img}">'
        if card.get("footer") is False:
            foot = ""
    elif k == "sketch":
        fs = _fs("sketch", text)
        img = (Path(card["image"]).resolve()).as_uri()
        lines = text.count("\n") + 1 if text.strip() else 0
        imgh = 1350 - 96 - 150 - 32 - (56 + int(lines * fs * 1.72) if lines else 0) - 10
        sk = f'<div class="sk pre">{_rich(text)}</div>' if lines else ""
        inner = (f'<style>:root{{--imgh:{imgh}px}}</style><div class="wrap"><div class="frame"><img src="{img}"></div>'
                 f'{sk}</div>')
    else:
        raise ValueError(f"v4 design has no card type '{k}' (cover / text / scene / image / sketch)")
    v = VARIANTS.get(bg, {"bg": "#000", "fg": "#fff"})
    css_vars = (f"--bg:{t['bg']};--ivory:{IVORY};--point:{t['point']};--title:{t['title']};--ink:{t['ink']};"
                f"--hl:{_hex_rgba(t['point'], .30)};--dark:{v['bg']};--light:{v['fg']};--fs:{fs}px;")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>:root{{{css_vars}}}{CSS}</style></head>'
            f'<body class="{" ".join(classes)}">{inner}{foot}</body></html>')
