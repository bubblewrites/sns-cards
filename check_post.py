"""v4 캐러셀 검수 (12/14 지침 4·5·6·10·11·12·14·15). 렌더한 뒤, 미리보기 보내기 전에 돌린다.

    python3 check_post.py posts/2026-12-15-p30-xxx.json

글자 수·줄 수, 장 수, 비슷한 문장 반복, 원문에 없는 문장, 그림 파일 누락, 마무리(CTA) 장,
상투적인 AI 문구, 캡션 존댓말을 찾아서 알려 준다. 자동으로 고치지는 않는다(특히 글씨를 줄여서 해결하지 않는다).
그 뒤 렌더된 이미지를 한 장씩 직접 열어 잘림·줄바꿈·이미지 누락을 눈으로 확인하는 일은 그대로 한다.

post JSON(v4)에 넣을 수 있는 검수용 필드:
  "source":  원문 텍스트 파일 경로(노션 본문을 그대로 저장, 예: sources/p30.txt) → 카드 문장이 원문에 있는지 대조
  "caption": 인스타그램 캡션 전문 → 평어체·상투 문구 확인
"""
import difflib
import json
import re
import sys
from pathlib import Path

# 지침 12: AI가 만든 듯한 일반적인 교훈·위로·감성 문구. 원문에 그대로 있으면 경고하지 않는다.
CLICHES = [
    "당신은 충분히", "충분히 잘하고", "괜찮아요", "괜찮다고 말해", "있는 그대로의", "오늘도 수고했", "스스로를 사랑",
    "잊지 마세요", "응원합니다", "응원할게", "함께해요", "기억하세요", "소중한 당신", "어쩌면 우리 모두",
    "그게 바로", "중요한 건", "결국 중요한", "진짜 행복", "작은 용기", "한 걸음씩", "마음 한켠", "그 자체로",
    # 12/14 [문체와 결말]에서 지수가 직접 짚은 것
    "어쩌면 우리는", "그제야 깨달았다", "그제야 알았다", "괜찮아, 충분해", "충분해",
]
CONTRAST = re.compile(r"[가-힣]+(?:이|가) 아니라[^.?!\n]*")   # 기계적인 대조문 "~가 아니라 ~다"
DANGLING = re.compile(r"(그런데|바로 그때|그러던 어느 날|그 순간|그리고)[.…,\s]*$")  # 연결어만 남기고 끝나는 장
CTA_WORDS = ["저장해", "팔로우", "공유해", "친구에게 보내", "프로필 링크에서", "댓글로"]
POLITE = re.compile(r"(요|니다|세요|까요)[.!?…]*$")


def norm(s):
    return re.sub(r"[\s\W_]+", "", s)


def plain(s):
    return re.sub(r"\*\*|\[\[|\]\]", "", s)


def main(path):
    posts = json.loads(Path(path).read_text(encoding="utf-8"))
    problems = 0
    for post in posts:
        print(f"■ {post.get('id')} 「{post.get('title', '')}」")
        if post.get("design") != "v4":
            print("  ! design이 v4가 아님 — 12/14 이후 새 게시물은 \"design\": \"v4\"")
        cards = post["cards"]
        n = len(cards)
        # 12/14 지수 결정(2) [6]: 장수는 참고용 — 범위를 맞추려고 핵심 장면을 지우지 않는다
        theme = post.get("theme") or post.get("category", "life")
        lo, hi = {"love": (9, 14), "class": (8, 12), "edu": (8, 12)}.get(theme, (7, 10))
        if n > 20:
            print(f"  ✗ {n}장 — 인스타 캐러셀 최대 20장"); problems += 1
        elif n > hi or n < lo:
            print(f"  · {n}장 — 이 연재의 참고 범위 {lo}~{hi}장 밖. 핵심 장면 때문이면 괜찮음(알림에 이유 적기)")
        if cards[0].get("type") not in ("cover", "image"):
            print("  ! 1장이 표지(cover/image)가 아님 — [8] 첫 장은 큰 제목·대사·첫 문장 + 범생이 삽화")
        original = ""
        if post.get("source") and Path(post["source"]).exists():
            original = norm(Path(post["source"]).read_text(encoding="utf-8"))
        else:
            print("  · source(원문 파일) 없음 — 원문 대조를 건너뜀")
        sketches = 0
        dark_scenes = 0
        short_run = 0
        texts = []
        for i, c in enumerate(cards, 1):
            k = c.get("type")
            t = plain(c.get("text", "") + ("\n" + c["small"] if c.get("small") else ""))
            if k in ("cta",) or any(w in t for w in CTA_WORDS):
                print(f"  ✗ {i}장: 저장·공유·팔로우 유도 장/문구 — 지침 11로 삭제"); problems += 1
            if k not in ("text", "scene", "image", "sketch", "cover"):
                print(f"  ✗ {i}장: v4에 없는 형식 '{k}' (cover/text/scene/image/sketch)"); problems += 1
            if k == "cover" and not c.get("brief") and "placeholder" in c.get("image", "art/sketch-placeholder.png"):
                print(f"  ✗ {i}장: 표지 삽화 설명(brief) 없음 — [8] 어떤 범생이 삽화를 넣을지 묘사"); problems += 1
            if k in ("image", "sketch", "cover"):
                img = c.get("image", "")
                if not img or not Path(img).exists() or "placeholder" in img:
                    print(f"  ✗ {i}장: 그림 파일 없음({img or '비어 있음'}) — 지수 그림 받기 전이면 미리보기에 '그림 자리'라고 알릴 것"); problems += 1
            if k == "sketch":
                sketches += 1
                if not c.get("brief"):
                    print(f"  ✗ {i}장: 스케치 장면 설명(brief) 없음 — 지침 10"); problems += 1
            if k == "scene" and c.get("bg") in (None, "theme"):
                dark_scenes += 1
            if "…" in t:
                print(f"  ! {i}장: '…' 생략 표시 — [11] 발행 문안은 자연스럽게 잇거나 빼기")
            if k in ("text", "scene", "sketch", "cover") and t.strip():
                chars = len(t.replace("\n", ""))
                lines = len([x for x in t.split("\n") if x.strip()])
                # 12/14 지수 결정(2) [6]: 본문 40~85자 우선, 필요하면 100~120자까지
                if k == "text" and (chars > 125 or lines > 9):
                    print(f"  ✗ {i}장: {chars}자·{lines}줄 — 120자/9줄 넘음. 같은 말 반복·설명부터 덜기(장면은 남김, 글씨 줄이기 금지)"); problems += 1
                elif k == "text" and (chars > 85 or lines > 7):
                    print(f"  · {i}장: {chars}자·{lines}줄 — 85자 넘음(120자까지 허용). 실제 화면에서 빽빽하지 않은지 보기")
                elif k == "text" and chars < 30:
                    print(f"  · {i}장: {chars}자 — 짧음. 사건의 정점·해석을 바꾸는 문장이 아니면 옆 장과 합치기")
                if k in ("text", "sketch"):
                    longl = [x for x in t.split("\n") if len(x) > 19]
                    if longl:
                        print(f"  ! {i}장: 19자 넘는 줄 {len(longl)}개 → 「{longl[0][:24]}」 (18자 안팎에서 끊기)")
                if k == "scene" and chars > 75:
                    print(f"  ✗ {i}장: 장면·강조형인데 {chars}자 — 한 줄 대사·장면만"); problems += 1
                texts.append((i, t))
                if original:
                    for frag in re.split(r"…|\n+", t):
                        f = norm(frag)
                        if len(f) >= 6 and f not in original:
                            print(f"  ! {i}장: 원문에 그대로 없는 문장 → 「{frag.strip()[:40]}」 (고친 문장이면 알림에 적기)")
                for w in CLICHES:
                    if w in t and norm(w) not in original:
                        print(f"  ! {i}장: 상투적 문구 '{w}'")
                for m in CONTRAST.finditer(t):
                    if norm(m.group(0)) not in original:
                        print(f"  ! {i}장: 대조문 → 「{m.group(0)[:40]}」 (원문에 없는 '~가 아니라 ~'면 빼기)")
                if DANGLING.search(t.strip()):
                    print(f"  ! {i}장: '그런데'·'바로 그때' 같은 연결어만 남기고 끝남 — 기대는 사건과 반응의 간격으로")
                if k == "sketch" and lines > 3:
                    print(f"  ! {i}장: 삽화 장인데 글이 {lines}줄 — 0~3줄 권장")
                if k == "scene" and not c.get("small") and chars < 15:
                    short_run += 1
                    if short_run >= 2:
                        print(f"  ! {i}장: 짧은 강조 장이 연달아 나옴 — 감탄사만으로 여러 장을 채우지 않기")
                else:
                    short_run = 0
        last = cards[-1]
        if last.get("type") == "image":
            print("  · 마지막 장이 그림만 — 가장 좋은 행동·대사·질문 하나로 끝나는지 보기")
        # [8] 중간 삽화: 4~6장 1 / 7~9장 1~2 / 10~12장 2 / 13장 이상 2~3 — 사건의 시작·관계의 변화·감정의 전환·대칭 장면에
        slo, shi = (1, 1) if n <= 6 else (1, 2) if n <= 9 else (2, 2) if n <= 12 else (2, 3)
        if sketches < slo or sketches > shi:
            print(f"  ! 중간 삽화 {sketches}장 — {n}장 게시물은 {slo}~{shi}장 권장")
        if dark_scenes > max(3, n // 3):
            print(f"  ! 진한 테마색 장이 {dark_scenes}개 — 가장 중요한 대사·생각에만, 나머지는 아이보리·옅은 테마색")
        # [11] 스레드와 비교: 스레드에는 있는데 캐러셀에 없는 문장(사건 정보·행동·계기·생생한 표현이면 복원 검토)
        thr = post.get("threads_thread") or []
        for j, item in enumerate(thr, 1):
            if "…" in item:
                print(f"  ✗ 스레드 {j}: '…' 생략 표시 — 발행 문안에서는 자연스럽게 잇거나 빼기"); problems += 1
            if len(item) > 500:
                print(f"  ✗ 스레드 {j}: {len(item)}자 — 500자 이하"); problems += 1
        if thr:
            carousel = norm(" ".join(plain(c.get("text", "") + c.get("small", "") + c.get("label", "")) for c in cards))
            missing = [x.strip() for item in thr for x in re.split(r"(?<=[.!?”’])\s+", item)
                       if len(norm(x)) >= 12 and norm(x) not in carousel]
            if missing:
                print(f"  · 스레드에만 있는 문장 {len(missing)}개 — 사건 이해·행동·감정 계기·비유 완성 문장이면 캐러셀에 복원:")
                for x in missing:
                    print(f"      - {x[:60]}")
        for a in range(len(texts)):
            for b in range(a + 1, len(texts)):
                ia, ta = texts[a]; ib, tb = texts[b]
                r = difflib.SequenceMatcher(None, norm(ta), norm(tb)).ratio()
                if r > 0.5:
                    print(f"  ! {ia}장·{ib}장 내용이 비슷함({r:.0%}) — 같은 말 반복이면 하나로")
        cap = post.get("caption")
        if cap:
            for line in cap.split("\n"):
                s = line.strip()
                if not s or s.startswith("#") or s.startswith("📖") or s.startswith("「") or "프로필 링크의 브런치" in s:
                    continue
                s = re.sub(r"[“\"][^”\"]*[”\"]", "", s)   # 원문 존댓말 대사(따옴표 안)는 그대로 둔다
                for sent in re.split(r"(?<=[.!?])\s+", s):
                    if sent.strip().endswith("?") and norm(sent) not in original:
                        print(f"  ! 캡션 질문 → 「{sent.strip()[:40]}」 (원문에 없는 유도 질문이면 빼기)")
                    if POLITE.search(sent.strip()):
                        print(f"  ! 캡션 존댓말 → 「{sent.strip()[:40]}」 (평어체로)")
            for w in CLICHES:
                if w in cap:
                    print(f"  ! 캡션 상투적 문구 '{w}'")
            for m in CONTRAST.finditer(cap):
                if norm(m.group(0)) not in original:
                    print(f"  ! 캡션 대조문 → 「{m.group(0)[:40]}」 (원문에 없는 '~가 아니라 ~' 문장이면 빼기)")
            if "프로필 링크의 브런치" in cap and not post.get("url"):
                print("  ✗ 캡션: 브런치에 공개 안 된 글(url 없음)인데 링크 안내가 있음 — 연재명만 남기기"); problems += 1
        print()
    print("문제 없음" if problems == 0 else f"고칠 것 {problems}개")
    return problems


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
