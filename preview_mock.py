"""게시물 미리보기 목업: Instagram 캐러셀 + Threads 스레드를 실제 화면 모양으로.

사용법:
    python3 preview_mock.py preview.json outdir/

preview.json:
{
  "title": "글 제목",
  "date": "12월 1일",                       # 선택
  "instagram": {"images": ["cards/2026-11-30/p01-1.jpg", ...], "caption": "..."},
  "threads":   {"topic": "에세이", "items": ["첫 글", "둘째 글", ...]}
}

결과: outdir/preview.html (이미지 내장, 옆으로 넘겨 보기·'더 보기' 동작)
      outdir/preview.png  (같은 화면 캡처, 휴대폰으로 보기용)
"""
import base64
import html
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = Path(__file__).parent
HANDLE = "bubblewrites95"
ACCENT = "#3A6599"


def img_data_uri(path, width=1080):
    im = Image.open(BASE / path).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def short_caption(text):
    # 피드에서 '더 보기' 전에 보이는 부분: 첫 줄(최대 약 60자)
    first = text.split("\n", 1)[0]
    if len(first) > 60:
        first = first[:58]
    return html.escape(first)


def fmt_caption(text):
    s = html.escape(text, quote=False)  # quote=False: "    s = html.escape(text)#x27;" would be caught by the hashtag regex
    return re.sub(r"(#[^\s#]+)", r'<span class="tag">\1</span>', s)


ICON = {
    "heart": '<path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.4 4.5 6.9 4.5c2 0 3.6 1.2 4.4 2.7.8-1.5 2.4-2.7 4.4-2.7 3.5 0 5.5 3.5 4.2 6.8-1.8 4.6-9.3 9.2-9.3 9.2z"/>',
    "comment": '<path d="M20.5 11.5a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.6-4.3A8.5 8.5 0 1 1 20.5 11.5z"/>',
    "send": '<path d="M21 3 10.2 13.8M21 3l-6.8 18-4-7.2L3 9.8 21 3z"/>',
    "bookmark": '<path d="M18.5 21 12 15.8 5.5 21V3.5h13V21z"/>',
    "repost": '<path d="M17 2.5 20.5 6 17 9.5M3.5 11V9a3 3 0 0 1 3-3h14M7 21.5 3.5 18 7 14.5M20.5 13v2a3 3 0 0 1-3 3h-14"/>',
    "more": '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
}


def icon(name, size=24):
    fill = 'fill="currentColor" stroke="none"' if name == "more" else 'fill="none" stroke="currentColor"'
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" {fill} stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,'Noto Sans CJK KR','Apple SD Gothic Neo',sans-serif;background:#eceef2;color:#111;
     padding:28px 16px 40px;word-break:keep-all}
h1{font-size:18px;text-align:center;margin-bottom:4px}
.sub{font-size:13px;color:#666;text-align:center;margin-bottom:24px}
.wrap{display:flex;flex-wrap:wrap;gap:32px;justify-content:center;align-items:flex-start}
.col{width:390px;max-width:100%}
.label{font-size:14px;font-weight:700;margin:0 4px 4px}
.note{font-size:12.5px;color:#666;margin:0 4px 10px;line-height:1.5}
.phone{background:#fff;border-radius:28px;overflow:hidden;box-shadow:0 8px 30px rgba(0,0,0,.12);border:1px solid #ddd}
.bar{height:44px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px;border-bottom:1px solid #efefef}
.av{width:32px;height:32px;border-radius:50%;background:ACCENT;color:#fff;display:flex;align-items:center;justify-content:center;
    font-size:14px;font-weight:700;flex:none}
/* instagram */
.ig-head{display:flex;align-items:center;gap:10px;padding:10px 12px}
.ig-head .name{font-weight:600;font-size:14px;flex:1}
.ig-media{position:relative}
.track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}
.track::-webkit-scrollbar{display:none}
.track img{width:100%;flex:none;aspect-ratio:4/5;object-fit:cover;scroll-snap-align:start;display:block}
.count{position:absolute;top:12px;right:12px;background:rgba(0,0,0,.65);color:#fff;font-size:12px;padding:3px 9px;border-radius:12px}
.nav{position:absolute;top:50%;transform:translateY(-50%);width:28px;height:28px;border-radius:50%;border:0;
     background:rgba(255,255,255,.85);font-size:16px;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.2)}
.nav.prev{left:8px}.nav.next{right:8px}
.ig-actions{display:flex;align-items:center;gap:14px;padding:10px 12px 4px;position:relative}
.dots{position:absolute;left:50%;transform:translateX(-50%);display:flex;gap:4px}
.dots i{width:6px;height:6px;border-radius:50%;background:#c7c7c7;display:block}
.dots i.on{background:#0095f6}
.ig-actions .bm{margin-left:auto}
.cap{padding:6px 12px 4px;font-size:14px;line-height:1.45}
.cap .full{display:none;white-space:pre-line}
.cap.open .full{display:inline}.cap.open .short{display:none}
.cap b{font-weight:600}
.more-btn{color:#737373;background:none;border:0;font-size:14px;cursor:pointer;padding:0}
.cap.open .more-btn{display:none}
.tag{color:#00376b}
.thumbs{display:grid;grid-template-columns:repeat(auto-fill,minmax(50px,1fr));gap:4px;margin-top:10px}
.thumbs img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:4px;display:block}
.thumbs-label{font-size:12px;color:#666;margin:14px 4px 0}
.date{font-size:11px;color:#737373;padding:4px 12px 14px}
/* threads */
.th-post{display:flex;gap:12px;padding:12px 14px 0}
.th-left{display:flex;flex-direction:column;align-items:center}
.th-line{width:2px;flex:1;background:#e3e3e3;margin:6px 0 -6px;min-height:20px}
.th-body{flex:1;min-width:0;padding-bottom:12px}
.th-meta{display:flex;align-items:center;gap:6px;font-size:14.5px}
.th-meta b{font-weight:600}
.th-meta .topic{color:#666}
.th-meta .t{color:#999}
.th-meta .m{margin-left:auto;color:#999}
.th-text{white-space:pre-line;font-size:15px;line-height:1.5;margin-top:3px}
.th-icons{display:flex;gap:18px;color:#444;margin-top:10px}
.len{font-size:11px;color:#aaa;margin-top:6px}
.len.over{color:#d33;font-weight:700}
""".replace("ACCENT", ACCENT)

JS = """
const t=document.querySelector('.track'),n=t.children.length,c=document.querySelector('.count'),d=[...document.querySelectorAll('.dots i')];
function upd(){const i=Math.round(t.scrollLeft/t.clientWidth);c.textContent=(i+1)+'/'+n;d.forEach((x,k)=>x.classList.toggle('on',k===i));}
t.addEventListener('scroll',upd);
document.querySelector('.prev').onclick=()=>t.scrollBy({left:-t.clientWidth,behavior:'smooth'});
document.querySelector('.next').onclick=()=>t.scrollBy({left:t.clientWidth,behavior:'smooth'});
document.querySelector('.more-btn').onclick=e=>e.target.closest('.cap').classList.add('open');
"""


def build_html(data):
    ig = data["instagram"]
    th = data["threads"]
    date = data.get("date", "")
    imgs = "".join(f'<img src="{img_data_uri(p)}" alt="">' for p in ig["images"])
    n = len(ig["images"])
    dots = "".join(f'<i class="{"on" if i == 0 else ""}"></i>' for i in range(n))

    posts = []
    items = th["items"]
    for i, text in enumerate(items):
        last = i == len(items) - 1
        topic = f' <span class="topic">› {html.escape(th["topic"])}</span>' if i == 0 and th.get("topic") else ""
        over = len(text) > 500
        posts.append(f"""
<div class="th-post"><div class="th-left"><div class="av">버</div>{'' if last else '<div class="th-line"></div>'}</div>
<div class="th-body"><div class="th-meta"><b>{HANDLE}</b>{topic}<span class="t">방금</span><span class="m">{icon('more',18)}</span></div>
<div class="th-text">{html.escape(text)}</div>
<div class="th-icons">{icon('heart',20)}{icon('comment',20)}{icon('repost',20)}{icon('send',20)}</div>
<div class="len{' over' if over else ''}">{len(text)}자{' — 500자 초과!' if over else ''}</div></div></div>""")

    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>게시물 미리보기</title><style>{CSS}</style></head><body>
<h1>{html.escape(data['title'])}</h1>
<div class="sub">실제로 올라갈 모습 미리보기 · 승인 전에는 게시되지 않아요</div>
<div class="wrap">
<div class="col"><div class="label">Instagram · 사진 {n}장 캐러셀</div>
<div class="note">한 게시물에 사진 {n}장이 따로 올라가고, 옆으로 넘겨 봐요. 캡션은 두 줄만 보이고 '더 보기'를 눌러야 펼쳐져요.</div>
<div class="phone"><div class="ig-head"><div class="av">버</div><div class="name">{HANDLE}</div>{icon('more',20)}</div>
<div class="ig-media"><div class="track">{imgs}</div><div class="count">1/{n}</div>
<button class="nav prev" aria-label="이전">‹</button><button class="nav next" aria-label="다음">›</button></div>
<div class="ig-actions">{icon('heart')}{icon('comment')}{icon('send')}<div class="dots">{dots}</div><span class="bm">{icon('bookmark')}</span></div>
<div class="cap"><b>{HANDLE}</b> <span class="short">{short_caption(ig["caption"])} ... <button class="more-btn">더 보기</button></span><span class="full">{fmt_caption(ig['caption'])}</span></div>
<div class="date">{html.escape(date)}</div></div>
<div class="thumbs-label">넘기면 나오는 순서</div><div class="thumbs">{imgs}</div></div>
<div class="col"><div class="label">Threads · {'짧은 단독 글' if len(items) == 1 else f'글 {len(items)}개 연결'} (텍스트만)</div>
<div class="note">{'사진·링크 없이 글 하나만 올라가요.' if len(items) == 1 else '사진·링크 없이 글만 올라가요. 피드에는 첫 글이 보이고, 누르면 이어진 글이 아래로 이어져요.'}</div>
<div class="phone"><div class="bar">스레드</div>{''.join(posts)}<div style="height:8px"></div></div></div>
</div><script>{JS}</script></body></html>"""


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    page_html = build_html(data)
    (out / "preview.html").write_text(page_html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 900, "height": 900}, device_scale_factor=2)
        pg.set_content(page_html, wait_until="load")
        pg.screenshot(path=str(out / "preview.png"), full_page=True)
        b.close()
    print(out / "preview.html", out / "preview.png")


if __name__ == "__main__":
    main()
