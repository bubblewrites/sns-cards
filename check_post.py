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
]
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
        if n > 12:
            print(f"  ✗ {n}장 — 최대 12장"); problems += 1
        elif n >= 10:
            print(f"  · {n}장 — 긴 서사일 때만 10~12장. 정말 필요한 장인지 다시 보기")
        elif n < 4:
            print(f"  ✗ {n}장 — 최소 4장"); problems += 1
        elif n < 6:
            print(f"  · {n}장 — 짧은 글이면 괜찮음")
        original = ""
        if post.get("source") and Path(post["source"]).exists():
            original = norm(Path(post["source"]).read_text(encoding="utf-8"))
        else:
            print("  · source(원문 파일) 없음 — 원문 대조를 건너뜀")
        sketches = 0
        texts = []
        for i, c in enumerate(cards, 1):
            k = c.get("type")
            t = plain(c.get("text", "") + ("\n" + c["small"] if c.get("small") else ""))
            if k in ("cta",) or any(w in t for w in CTA_WORDS):
                print(f"  ✗ {i}장: 저장·공유·팔로우 유도 장/문구 — 지침 11로 삭제"); problems += 1
            if k not in ("text", "scene", "image", "sketch"):
                print(f"  ✗ {i}장: v4에 없는 형식 '{k}' (text/scene/image/sketch)"); problems += 1
            if k in ("image", "sketch"):
                img = c.get("image", "")
                if not img or not Path(img).exists() or "placeholder" in img:
                    print(f"  ✗ {i}장: 그림 파일 없음({img or '비어 있음'}) — 지수 그림 받기 전이면 미리보기에 '그림 자리'라고 알릴 것"); problems += 1
            if k == "sketch":
                sketches += 1
                if not c.get("brief"):
                    print(f"  ✗ {i}장: 스케치 장면 설명(brief) 없음 — 지침 10"); problems += 1
            if k in ("text", "scene", "sketch") and t.strip():
                chars = len(t.replace("\n", ""))
                lines = len([x for x in t.split("\n") if x.strip()])
                if k == "text" and (chars > 90 or lines >= 6):
                    print(f"  ✗ {i}장: {chars}자·{lines}줄 — 90자/6줄 넘음. 중복 설명부터 덜기(글씨 줄이기 금지)"); problems += 1
                elif k == "text" and (chars > 75 or lines > 5):
                    print(f"  · {i}장: {chars}자·{lines}줄 — 기준(35~75자, 2~5줄)보다 조금 김")
                elif k == "text" and chars < 35:
                    print(f"  · {i}장: {chars}자 — 짧음. 옆 장과 합칠 수 있는지 보기")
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
        if sketches == 0:
            print("  · 스케치 0장 — 행동·감정의 전환 장면에 1~2장 권장")
        elif sketches > 2:
            print(f"  ✗ 스케치 {sketches}장 — 1~2장"); problems += 1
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
                for sent in re.split(r"(?<=[.!?])\s+", s):
                    if POLITE.search(sent.strip()):
                        print(f"  ! 캡션 존댓말 → 「{sent.strip()[:40]}」 (평어체로)")
            for w in CLICHES:
                if w in cap:
                    print(f"  ! 캡션 상투적 문구 '{w}'")
        print()
    print("문제 없음" if problems == 0 else f"고칠 것 {problems}개")
    return problems


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
