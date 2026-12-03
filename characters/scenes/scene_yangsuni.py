"""표지 장면 「1부 1화. 내가 알던 단 하나의 사랑」 — '나도 크면 저런 사람을 만나겠지. 서로가 없으면 안 되는 애틋한 사람을.'
저녁 거실: 창문·커튼, 장식장 위에 벽 보고 돌아앉은 양순이(양 인형). 서로 기대 선 엄마(올림머리)·아빠(넥타이)를
오른쪽의 어린 범생이가 반짝이는 눈으로 바라본다. 사람은 모두 범생이 시트 포즈(엄마·아빠는 포니테일·고무줄을 지운 버전)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scenekit import LINE, Scene, person, sheep_back  # noqa: E402

L, F = "#d99aaa", "#fbeff1"   # soft theme line / fill for the background
s = Scene(1080, 760)

# --- background (soft lines only) ---
s.raw(f'''<g fill="none" stroke="{L}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
  <line x1="20" y1="700" x2="1060" y2="700"/>
  <rect x="600" y="150" width="300" height="250" rx="10" fill="{F}"/>
  <line x1="750" y1="150" x2="750" y2="400"/><line x1="600" y1="275" x2="900" y2="275"/>
  <path d="M575,130 L925,130"/>
  <path d="M585,135 q-14,140 6,300 l40,0 q-10,-150 0,-300 z" fill="#f6dce2"/>
  <path d="M915,135 q14,140 -6,300 l-40,0 q10,-150 0,-300 z" fill="#f6dce2"/>
  <rect x="24" y="520" width="250" height="130" rx="14" fill="{F}"/>
  <line x1="149" y1="535" x2="149" y2="635"/>
  <line x1="46" y1="650" x2="46" y2="690"/><line x1="252" y1="650" x2="252" y2="690"/>
</g>''')
# 양순이 on the sideboard, turned to face the wall (back view)
sheep_back(s, 92, 520, size=0.78)

# --- mom & dad leaning toward each other ---
person(s, "characters/poses/shy.png", cx=300, bottom=740, height=440, kind="man", lean=4)
person(s, "characters/poses/shy.png", cx=560, bottom=740, height=410, kind="woman", lean=-5)
s.raw(f'<path d="M432,206 c-12,-22 -44,-15 -39,8 c3,17 25,29 39,41 c14,-12 36,-24 39,-41 c5,-23 -27,-30 -39,-8 z" '
      f'fill="#e0566a" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')

# --- little 범생이 on the right, facing left toward them ---
s.pose("characters/poses/moved.png", cx=905, bottom=745, height=340)

if __name__ == "__main__":
    print(s.save(Path(__file__).resolve().parent / "yangsuni.png"))
