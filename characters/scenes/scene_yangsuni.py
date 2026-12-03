"""표지 장면: 소파에 기대 앉은 두 사람(엄마·아빠, 머리 없는 기본 캐릭터) + 앞에서 반짝이는 눈으로 두 손 모은 어린 범생이.
「1부 1화. 내가 알던 단 하나의 사랑」 — '나도 크면 저런 사람을 만나겠지. 서로가 없으면 안 되는 애틋한 사람을.'
범생이는 모델링시트 '감동' 포즈를 그대로 쓰고, 배경·다른 인물은 시트와 같은 선 스타일로 그린다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scenekit import Scene, feet, sitting_person  # noqa: E402

THEME = {"line": "#d99aaa", "fill": "#fbeff1", "heart": "#e0566a"}
s = Scene(1080, 760)

# couch back + arms (soft lines only, like the reference)
s.raw(f'''<g fill="{THEME["fill"]}" stroke="{THEME["line"]}" stroke-width="7" stroke-linejoin="round">
  <rect x="440" y="260" width="560" height="320" rx="70"/>
  <rect x="400" y="400" width="96" height="250" rx="44"/>
  <rect x="944" y="400" width="96" height="250" rx="44"/>
</g>''')
# two people leaning into each other (heads just touching)
sitting_person(s, 630, 345, r=88, lean=6, eyes="happy", legs_visible=False)
sitting_person(s, 812, 345, r=88, lean=-6, eyes="happy", legs_visible=False)
# seat cushion in front hides the legs
s.raw(f'<rect x="480" y="528" width="480" height="92" rx="30" fill="{THEME["fill"]}" stroke="{THEME["line"]}" stroke-width="7"/>')
# small heart between the heads
s.raw(f'<path d="M721,210 c-14,-26 -52,-18 -46,10 c4,20 30,34 46,48 c16,-14 42,-28 46,-48 c6,-28 -32,-36 -46,-10 z" '
      f'fill="{THEME["heart"]}" stroke="#1d1d1f" stroke-width="6" stroke-linejoin="round"/>')
# little 범생이 in front (sheet pose, unchanged)
s.pose("characters/poses/moved.png", cx=220, bottom=748, height=470)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parent / "yangsuni.png"))
